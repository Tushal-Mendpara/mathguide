import { useEffect, useState } from "react";
import { Link, NavLink, Outlet, useLocation, useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import { useAuth } from "../context/AuthContext";

const LINKS = [
  ["", "Desk"],
  ["textbook", "Textbook"],
  ["book", "Book"],
  ["visualize", "Visualize"],
  ["practice", "Practice"],
  ["tutor", "Tutor"],
];

export function BrandBar({ children }) {
  return (
    <header className="border-b border-line bg-card/90">
      <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
        <Link to="/" className="flex items-center gap-3">
          <span className="grid h-9 w-9 place-items-center rounded-lg bg-navy font-serif text-lg text-paper">M</span>
          <span>
            <span className="block font-serif text-xl leading-none">MathGuide</span>
            <span className="text-xs text-navy/70">Standards 6 to 10</span>
          </span>
        </Link>
        <div className="flex items-center gap-3 text-sm">{children}</div>
      </div>
    </header>
  );
}

export function ClassLayout() {
  const { classId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [info, setInfo] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    setInfo(null);
    setError("");
  }, [classId]);

  useEffect(() => {
    let live = true;
    api(`/classes/${classId}`)
      .then((data) => {
        if (live) setInfo(data);
      })
      .catch((err) => {
        if (live) setError(err.message);
      });
    return () => {
      live = false;
    };
  }, [classId, location.pathname]);

  if (error) {
    return (
      <div className="p-8">
        <p className="text-clay">{error}</p>
        <Link to="/" className="btn mt-4">
          Back to classes
        </Link>
      </div>
    );
  }

  if (!info) return <p className="p-10 text-navy">Opening your class…</p>;

  const cls = info.class;

  return (
    <div className="min-h-screen">
      <BrandBar>
        <span className="rounded-full bg-sand px-3 py-1 font-semibold text-navy">
          {cls.board} · Standard {cls.standard}
        </span>
        <span className="hidden text-navy/80 sm:inline">{user?.name}</span>
        <button
          className="btn-ghost"
          onClick={() => {
            logout();
            navigate("/login");
          }}
        >
          Log out
        </button>
      </BrandBar>
      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 md:grid-cols-[180px_minmax(0,1fr)]">
        <nav className="flex gap-2 overflow-auto md:flex-col">
          {LINKS.map(([path, label]) => (
            <NavLink
              key={label}
              to={path ? `/class/${classId}/${path}` : `/class/${classId}`}
              end={path === ""}
              className={({ isActive }) =>
                `rounded-lg px-3 py-2 text-sm font-semibold ${
                  isActive ? "bg-navy text-paper" : "text-navy hover:bg-sand"
                }`
              }
            >
              {label}
            </NavLink>
          ))}
        </nav>
        <main>
          <Outlet context={{ info }} />
        </main>
      </div>
    </div>
  );
}
