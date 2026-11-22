export function SmallAvatar() {
  return (
    <div className="elara-avatar">
      <svg viewBox="0 0 100 100" width="44" height="44" role="img" aria-label="Elara">
        <defs>
          <radialGradient id="elaraCore" cx="40%" cy="32%">
            <stop offset="0" stopColor="#1d6f8c" />
            <stop offset="1" stopColor="#041a27" />
          </radialGradient>
        </defs>
        <g className="elara-orbit">
          <ellipse cx="50" cy="50" rx="46" ry="15" fill="none" stroke="#55e2f7" strokeWidth="1.6" opacity=".75" />
          <circle cx="96" cy="50" r="3.6" fill="#9eeaff" />
        </g>
        <circle cx="50" cy="50" r="27" fill="url(#elaraCore)" stroke="#55e2f7" strokeWidth="2" />
        <path d="M50 14 L58 26 L42 26 Z" fill="#55e2f7" />
        <g className="elara-eyes">
          <ellipse cx="41" cy="50" rx="4" ry="6" fill="#9eeaff" />
          <ellipse cx="59" cy="50" rx="4" ry="6" fill="#9eeaff" />
        </g>
        <path d="M43 63 Q50 68 57 63" stroke="#55e2f7" strokeWidth="2.2" fill="none" strokeLinecap="round" />
      </svg>
    </div>
  );
}
