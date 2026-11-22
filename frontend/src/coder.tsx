import { useState } from "react";

const CODE = [58, 80, 46, 72, 64, 88, 40, 70, 52, 84];

export function CoderGirl() {
  const [missing, setMissing] = useState(false);

  return (
    <div className="coder-card">
      {!missing && <img src="/coder.jpg" alt="Elara coding at her desk" onError={() => setMissing(true)} className="coder-img" />}
      <div className="coder-scan" />
      <div className="coder-monitor">
        <div className="coder-feed">
          {[...CODE, ...CODE].map((width, i) => <span key={i} style={{ width: `${width}%` }} />)}
        </div>
      </div>
      <div className="coder-keys" />
      <span className="coder-sym s1">{"</>"}</span>
      <span className="coder-sym s2">{"{ }"}</span>
      <span className="coder-sym s3">01</span>
      <span className="coder-sym s4">{"=>"}</span>
    </div>
  );
}
