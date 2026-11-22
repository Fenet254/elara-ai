import { useState } from "react";

const ROWS = [62, 84, 48, 76, 58, 90, 40];

export function CoderGirl() {
  const [missing, setMissing] = useState(false);

  return (
    <div className="coder-card">
      {!missing && <img src="/coder.png" alt="Elara coding" onError={() => setMissing(true)} className="coder-img" />}
      <div className="coder-scan" />
      <span className="coder-sym s1">{"</>"}</span>
      <span className="coder-sym s2">{"{ }"}</span>
      <span className="coder-sym s3">01</span>
      <span className="coder-sym s4">{"=>"}</span>
      <div className="coder-screen">
        <div className="coder-bar"><i /><i /><i /></div>
        {ROWS.map((width, i) => (
          <div key={i} className="coder-row" style={{ width: `${width}%`, animationDelay: `${i * 0.45}s` }} />
        ))}
        <span className="coder-caret" />
      </div>
    </div>
  );
}
