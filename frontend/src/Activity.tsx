import { useEffect, useState } from "react";
import { API } from "./data";

type Item = { type: string; repo: string; date: string; url: string };

export function Activity() {
  const [items, setItems] = useState<Item[]>([]);

  useEffect(() => {
    fetch(`${API}/activity`)
      .then((res) => res.json())
      .then((data) => setItems(data.events ?? []))
      .catch(() => setItems([]));
  }, []);

  if (items.length === 0) return null;

  return (
    <div className="panel p-3 shrink-0">
      <div className="text-sm font-semibold mb-2">Live GitHub activity</div>
      <ul className="flex flex-col gap-1.5 text-xs">
        {items.map((item, i) => (
          <li key={i}>
            <a href={item.url} target="_blank" rel="noreferrer" className="hover:opacity-80">
              <span className="font-semibold">{item.repo}</span>{" "}
              <span className="soft">{"\u00B7"} {item.type} {"\u00B7"} {item.date}</span>
            </a>
          </li>
        ))}
      </ul>
    </div>
  );
}
