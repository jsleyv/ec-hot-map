
export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    // Health check
    if (url.pathname === "/api/health") {
      return Response.json({
        status: "online",
        worker: "ec-hot-map",
        database: Boolean(env.DB)
      });
    }

    // Incident API
    if (url.pathname === "/api/incidents") {
      if (!env.DB) {
        return Response.json(
          { error: "Database binding missing" },
          { status: 503 }
        );
      }

      try {
        const incidents = await env.DB
          .prepare(
            "SELECT * FROM incidents ORDER BY occurred_at DESC"
          )
          .all();

        return Response.json(incidents.results, {
          headers: {
            "Cache-Control": "no-store"
          }
        });
      } catch (error) {
        return Response.json(
          { error: error.message },
          { status: 500 }
        );
      }
    }

    // Static map files
    return env.ASSETS.fetch(request);
  }
};
