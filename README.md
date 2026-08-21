# Moments: age and countdown dashboard

Moments is a beginner-friendly full-stack app that displays a live age and sorted countdowns. React renders the browser interface, Express serves JSON through an API, and Vite provides the development and production build tools. The original Python terminal app remains available in `app.py`.

## Run the web app

You need Node.js 20.19+ (or 22.12+) and npm. After installing them:

```bash
npm install
npm run dev
```

Open `http://localhost:5173`. Vite serves React and forwards `/api` requests to Express on port 3001.

```bash
npm test       # test countdown utilities
npm run build  # compile the production site into dist/
npm start      # serve the API and an existing dist/ bundle
```

For a production-like run, use `npm run build`, then `npm start`, and open `http://localhost:3001`.

## How it was developed

### 1. Define the data contract

`server/data/events.json` is the single data source. It contains a `birthDate` and an `events` array. Each event has a stable `id`, display text, an ISO 8601 date with an explicit UTC offset, and a category. The explicit offset keeps deadlines consistent between server and browser.

### 2. Build the API

`server/server.js` exposes `GET /api/events`. It reads JSON on every request, so edits appear without a restart. Errors become a safe JSON response. In production, Express also serves Vite's compiled `dist` directory. Test the API independently with `curl http://localhost:3001/api/events`.

### 3. Isolate time calculations

`src/time.js` contains ordinary functions for age and countdown calculations. Keeping arithmetic outside React makes it easier to test. Past events clamp to zero and receive an `expired` flag. `src/time.test.js` covers unit splitting, expired events, and a birthday that has not occurred yet this year.

### 4. Build reusable React components

`src/App.jsx` uses state for the clock, API result, and errors. Effects update the clock and fetch data. Props let `CountdownCard` and `TimeGrid` share markup. Events are copied and sorted before rendering. Loading, error, and empty states are included, and an `AbortController` prevents stale request updates.

### 5. Connect the two servers

During development, Vite and Express use different ports. `vite.config.js` proxies `/api` to Express, so frontend code can fetch `/api/events` without hard-coding a deployment hostname or enabling broad CORS rules.

### 6. Style and accessibility

`src/styles.css` provides a responsive grid, mobile layouts, readable contrast, tabular timer numbers, and reduced-motion support. Semantic headings, `time` elements, status text, and alert roles provide useful assistive-technology context.

## Customize the dashboard

Edit `server/data/events.json`. Dates should include a timezone offset:

```json
{
  "id": "launch-day",
  "title": "Launch day",
  "description": "Ship the first release",
  "date": "2027-03-15T09:00:00-04:00",
  "category": "work"
}
```

The data flow is: `events.json` → Express API → React state → countdown components → browser.

## Verification status and stopping point

Implementation and static checks were completed within the requested 10-minute window. JSON parsing and `git diff --check` passed. This environment lacks `node` and `npm`, so dependency installation, JavaScript tests, production build, and browser inspection could not be run here. Follow `.todo` after installing Node.js. Optional forms, dark mode, filters, and deployment are future enhancements and are not required by the plan's success criteria.

## Original terminal app

The existing Python version still runs with `python3 app.py`; its tests remain in `tests/test_app.py`.
