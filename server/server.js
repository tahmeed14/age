import express from "express";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";

const app = express();
const port = Number(process.env.PORT) || 3001;
const root = path.dirname(fileURLToPath(import.meta.url));
const dataPath = path.join(root, "data", "events.json");
const publicPath = path.resolve(root, "..", "dist");

app.disable("x-powered-by");
app.get("/api/events", async (_request, response, next) => {
  try {
    const data = JSON.parse(await readFile(dataPath, "utf8"));
    response.json(data);
  } catch (error) {
    next(error);
  }
});

app.use(express.static(publicPath));
app.get("/{*path}", (request, response, next) => {
  if (request.path.startsWith("/api/")) return next();
  response.sendFile(path.join(publicPath, "index.html"));
});

app.use((error, _request, response, _next) => {
  console.error(error);
  response.status(500).json({ error: "Unable to load event data." });
});

app.listen(port, () => console.log(`Dashboard API listening on http://localhost:${port}`));
