import { useEffect, useMemo, useState } from "react";
import { calculateAge, calculateRemainingTime } from "./time.js";

const units = ["days", "hours", "minutes", "seconds"];

function TimeGrid({ values, age = false }) {
  const visibleUnits = age ? ["years", ...units] : units;
  return <div className={`time-grid ${age ? "age-grid" : ""}`}>
    {visibleUnits.map((unit) => <div className="time-unit" key={unit}>
      <strong>{String(values[unit] ?? 0).padStart(unit === "years" ? 2 : 2, "0")}</strong>
      <span>{unit}</span>
    </div>)}
  </div>;
}

function CountdownCard({ event, now }) {
  const remaining = calculateRemainingTime(event.date, now);
  return <article className={`event-card ${remaining.expired ? "expired" : ""}`}>
    <div className="card-heading">
      <span className={`category ${event.category}`}>{event.category}</span>
      <time dateTime={event.date}>{new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(event.date))}</time>
    </div>
    <h3>{event.title}</h3>
    <p>{event.description}</p>
    {remaining.expired ? <div className="finished">Event has passed</div> : <TimeGrid values={remaining} />}
  </article>;
}

export default function App() {
  const [now, setNow] = useState(new Date());
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/events", { signal: controller.signal })
      .then((response) => {
        if (!response.ok) throw new Error("The server returned an error.");
        return response.json();
      })
      .then(setData)
      .catch((reason) => reason.name !== "AbortError" && setError(reason.message));
    return () => controller.abort();
  }, []);

  const events = useMemo(() => [...(data?.events ?? [])].sort((a, b) => new Date(a.date) - new Date(b.date)), [data]);

  return <main>
    <header className="hero">
      <p className="eyebrow">Make every second count</p>
      <h1>Moments</h1>
      <p className="intro">A quiet place to see how far you’ve come—and what you’re looking forward to.</p>
    </header>

    {data?.birthDate && <section className="age-card" aria-labelledby="age-title">
      <div><p className="eyebrow">Your journey so far</p><h2 id="age-title">Live age</h2></div>
      <TimeGrid values={calculateAge(data.birthDate, now)} age />
    </section>}

    <section aria-labelledby="events-title">
      <div className="section-heading"><div><p className="eyebrow">On the horizon</p><h2 id="events-title">Upcoming moments</h2></div><span>{events.length} events</span></div>
      {!data && !error && <p className="status" role="status">Gathering your moments…</p>}
      {error && <p className="status error" role="alert">Couldn’t load events: {error} Start the API and try again.</p>}
      {data && events.length === 0 && <p className="status">No countdowns yet. Add one in <code>server/data/events.json</code>.</p>}
      <div className="event-grid">{events.map((event) => <CountdownCard event={event} now={now} key={event.id} />)}</div>
    </section>
    <footer>Dates appear in your browser’s local timezone.</footer>
  </main>;
}
