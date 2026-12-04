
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

    // Temporary database diagnostic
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
            "SELECT id, city, state, category, description, latitude, longitude, occurred_at, status FROM incidents ORDER BY id"
          )
          .all();

        return Response.json({
          database: "ec-hot-map-db",
          rowCount: incidents.results.length,
          rows: incidents.results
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
