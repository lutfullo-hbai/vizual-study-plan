const modules = [
  { id: "phase-0", title: "Phase 0", note: "Dasturlashga kirish (Python)" },
  { id: "phase-1", title: "Phase 1", note: "Engineering Fundamentals" },
  { id: "phase-2", title: "Phase 2", note: "Core Systems" },
  { id: "phase-3", title: "Phase 3", note: "Specialization" },
];

export default function Home() {
  return (
    <main className="page">
      <div className="hero">
        <p className="eyebrow">Visual Academy · MVP skeleton</p>
        <h1>AI Engineeringni ko‘rib, bosib, sinab o‘rganing.</h1>
        <p className="lead">
          Platforma skeleti tayyor. Keyingi bosqichlarda darslar, vizual sahnalar,
          quiz va AI Tutor qo‘shiladi.
        </p>
        <div className="grid">
          {modules.map((module) => (
            <article key={module.id} className="card">
              <p className="card-id">{module.title}</p>
              <h2>{module.note}</h2>
            </article>
          ))}
        </div>
      </div>
    </main>
  );
}
