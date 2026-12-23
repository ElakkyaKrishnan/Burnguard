const W = 600;
const H = 190;
const PAD = { left: 52, right: 26, top: 10, bottom: 26 };
 
export default function LineChart({ title, points, color }) {
  const xs = points.map((p) => p.x);
  const ys = points.map((p) => p.y);
  const xMin = Math.min(...xs);
  const xMax = Math.max(...xs);
  let yMin = Math.min(...ys);
  let yMax = Math.max(...ys);
  if (yMin === yMax) {
    yMin -= 1;
    yMax += 1;
  }
  const margin = (yMax - yMin) * 0.08;      // a little space above and below
  yMin -= margin;
  yMax += margin;
 
  // turn a data value into a position on the picture
  const width = W - PAD.left - PAD.right;
  const height = H - PAD.top - PAD.bottom;
  const px = (x) => PAD.left + ((x - xMin) / (xMax - xMin)) * width;
  const py = (y) => H - PAD.bottom - ((y - yMin) / (yMax - yMin)) * height;
 
  const line = points.map((p) => `${px(p.x)},${py(p.y)}`).join(" ");
  const yTicks = [0, 1, 2, 3].map((i) => yMin + ((yMax - yMin) * i) / 3);
  const xTicks = [0, 1, 2, 3].map((i) => Math.round(xMin + ((xMax - xMin) * i) / 3));
  const decimals = yMax - yMin < 1 ? 3 : 1;
 
  return (
    <div className="chart-box">
      <h3>{title}</h3>
      <svg viewBox={`0 0 ${W} ${H}`}>
        {yTicks.map((t) => (
          <g key={t}>
            <line x1={PAD.left} x2={W - PAD.right} y1={py(t)} y2={py(t)}
              stroke="#eef0f2" />
            <text x={PAD.left - 6} y={py(t) + 4} textAnchor="end">
              {t.toFixed(decimals)}
            </text>
          </g>
        ))}
        {xTicks.map((t) => (
          <text key={t} x={px(t)} y={H - 8} textAnchor="middle">{t} min</text>
        ))}
        <polyline points={line} fill="none" stroke={color} strokeWidth="1.6" />
      </svg>
    </div>
  );
}