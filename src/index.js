
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;

    const json = (data, status = 200) =>
      Response.json(data, {
        status,
        headers: { "Cache-Control": "no-store" }
      });

    // Health check
    if (path === "/api/health") {
      return json({
        status: "online",
        worker: "ec-hot-map",
        database: Boolean(env.DB)
      });
    }

    if (!env.DB) {
      return json({ error: "Database unavailable" }, 503);
    }

    // Public incident map: read-only
    if (path === "/api/incidents" && request.method === "GET") {
      try {
        const result = await env.DB
          .prepare(
            "SELECT * FROM incidents ORDER BY occurred_at DESC"
          )
          .all();

        return json(result.results);
      } catch (error) {
        return json({ error: error.message }, 500);
      }
    }

    // Public contributor application.
    // Requires Cloudflare Turnstile verification.
    if (path === "/api/applications" && request.method === "POST") {
      if (!env.TURNSTILE_SECRET_KEY) {
        return json({
          error: "Application security is not configured yet"
        }, 503);
      }

      let data;

      try {
        data = await request.json();
      } catch {
        return json({ error: "Invalid JSON" }, 400);
      }

      const fullName = String(data.full_name || "").trim();
      const email = String(data.email || "").trim().toLowerCase();
      const organization = String(data.organization || "").trim();
      const position = String(data.position || "").trim();
      const website = String(data.website_url || "").trim();
      const reason = String(data.reason || "").trim();
      const turnstileToken = String(data.turnstile_token || "");

      // Honeypot field. Real users should leave this empty.
      if (String(data.company_website || "").trim()) {
        return json({ error: "Application rejected" }, 400);
      }

      if (!fullName || fullName.length > 120) {
        return json({ error: "Enter a valid full name" }, 400);
      }

      if (
        !email ||
        email.length > 254 ||
        !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)
      ) {
        return json({ error: "Enter a valid email address" }, 400);
      }

      if (
        organization.length > 160 ||
        position.length > 120 ||
        reason.length > 2000
      ) {
        return json({ error: "One or more fields are too long" }, 400);
      }

      if (website) {
        try {
          const parsed = new URL(website);
          if (!["http:", "https:"].includes(parsed.protocol)) {
            throw new Error("Invalid protocol");
          }
        } catch {
          return json({ error: "Enter a valid website URL" }, 400);
        }
      }

      if (!turnstileToken) {
        return json({ error: "Bot verification required" }, 400);
      }

      // Verify the applicant with Cloudflare Turnstile.
      try {
        const verification = await fetch(
          "https://challenges.cloudflare.com/turnstile/v0/siteverify",
          {
            method: "POST",
            headers: {
              "Content-Type": "application/x-www-form-urlencoded"
            },
            body: new URLSearchParams({
              secret: env.TURNSTILE_SECRET_KEY,
              response: turnstileToken,
              remoteip: request.headers.get("CF-Connecting-IP") || ""
            })
          }
        );

        const result = await verification.json();

        if (!result.success) {
          return json({ error: "Bot verification failed" }, 403);
        }
      } catch {
        return json({ error: "Bot verification unavailable" }, 503);
      }

      try {
        const existing = await env.DB
          .prepare(
            "SELECT id FROM applications WHERE email = ? AND status = 'pending'"
          )
          .bind(email)
          .first();

        if (existing) {
          return json({
            error: "An application from this email is already pending"
          }, 409);
        }

        const inserted = await env.DB
          .prepare(`
            INSERT INTO applications
              (full_name, email, organization, position, website_url, reason)
            VALUES (?, ?, ?, ?, ?, ?)
          `)
          .bind(
            fullName,
            email,
            organization || null,
            position || null,
            website || null,
            reason || null
          )
          .run();

        return json({
          success: true,
          application_id: inserted.meta.last_row_id,
          message: "Application received for review"
        }, 201);
      } catch (error) {
        return json({ error: error.message }, 500);
      }
    }

    // Administrator authentication.
    const adminRoutes =
      path === "/api/admin/applications" ||
      /^\/api\/admin\/applications\/\d+\/review$/.test(path);

    if (adminRoutes) {
      if (!env.ADMIN_TOKEN) {
        return json({
          error: "Administrator security is not configured"
        }, 503);
      }

      const authorization = request.headers.get("Authorization") || "";
      const suppliedToken = authorization.startsWith("Bearer ")
        ? authorization.slice(7)
        : "";

      if (suppliedToken !== env.ADMIN_TOKEN) {
        return json({ error: "Unauthorized" }, 401);
      }
    }

    // Administrator: list applications.
    if (
      path === "/api/admin/applications" &&
      request.method === "GET"
    ) {
      try {
        const status = url.searchParams.get("status") || "pending";
        const allowed = ["pending", "approved", "rejected", "withdrawn"];

        if (!allowed.includes(status)) {
          return json({ error: "Invalid application status" }, 400);
        }

        const result = await env.DB
          .prepare(`
            SELECT *
            FROM applications
            WHERE status = ?
            ORDER BY submitted_at ASC
            LIMIT 100
          `)
          .bind(status)
          .all();

        return json(result.results);
      } catch (error) {
        return json({ error: error.message }, 500);
      }
    }

    // Administrator: approve or reject an application.
    const reviewMatch = path.match(
      /^\/api\/admin\/applications\/(\d+)\/review$/
    );

    if (reviewMatch && request.method === "POST") {
      const applicationId = Number(reviewMatch[1]);

      let data;

      try {
        data = await request.json();
      } catch {
        return json({ error: "Invalid JSON" }, 400);
      }

      const decision = String(data.decision || "");
      const notes = String(data.review_notes || "").trim();

      if (!["approved", "rejected"].includes(decision)) {
        return json({
          error: "Decision must be approved or rejected"
        }, 400);
      }

      if (notes.length > 2000) {
        return json({ error: "Review notes are too long" }, 400);
      }

      try {
        const application = await env.DB
          .prepare(
            "SELECT * FROM applications WHERE id = ? AND status = 'pending'"
          )
          .bind(applicationId)
          .first();

        if (!application) {
          return json({
            error: "Pending application not found"
          }, 404);
        }

        if (decision === "approved") {
          const existingContributor = await env.DB
            .prepare("SELECT id FROM contributors WHERE email = ?")
            .bind(application.email)
            .first();

          if (existingContributor) {
            return json({
              error: "A contributor already uses this email"
            }, 409);
          }
        }

        const statements = [
          env.DB.prepare(`
            UPDATE applications
            SET status = ?,
                reviewed_at = CURRENT_TIMESTAMP,
                reviewed_by = 'admin',
                review_notes = ?
            WHERE id = ? AND status = 'pending'
          `).bind(decision, notes || null, applicationId)
        ];

        if (decision === "approved") {
          statements.push(
            env.DB.prepare(`
              INSERT OR IGNORE INTO contributors
                (application_id, full_name, email, organization, verified_by)
              SELECT id, full_name, email, organization, 'admin'
              FROM applications
              WHERE id = ? AND status = 'approved'
            `).bind(applicationId)
          );
        }

        await env.DB.batch(statements);

        return json({
          success: true,
          application_id: applicationId,
          decision,
          contributor_created: decision === "approved"
        });
      } catch (error) {
        return json({ error: error.message }, 500);
      }
    }

    // Unknown API routes stay closed.
    if (path.startsWith("/api/")) {
      return json({ error: "API route not found" }, 404);
    }

    // Serve the existing map and static files.
    return env.ASSETS.fetch(request);
  }
};
