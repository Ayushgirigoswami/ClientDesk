/* Crisp zero-dependency SVG charts styled with the ClientDesk palette */
const Charts = {
  renderTrendChart(data) {
    if (!data || !data.length) return `<div class="empty-state">No trend data yet.</div>`;
    const width = 640;
    const height = 220;
    const padL = 34;
    const padR = 16;
    const padT = 18;
    const padB = 34;
    const chartW = width - padL - padR;
    const chartH = height - padT - padB;
    const maxVal = Math.max(
      4,
      ...data.map((d) => Math.max(d.created || 0, d.resolved || 0))
    );
    const stepX = data.length > 1 ? chartW / (data.length - 1) : chartW;

    const pt = (val, i) => ({
      x: padL + i * stepX,
      y: padT + chartH - (val / maxVal) * chartH,
    });

    const createdPts = data.map((d, i) => pt(d.created, i));
    const resolvedPts = data.map((d, i) => pt(d.resolved, i));

    const toLine = (pts) => pts.map((p, i) => `${i === 0 ? "M" : "L"}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(" ");
    const toArea = (pts) =>
      `${toLine(pts)} L${pts[pts.length - 1].x.toFixed(1)},${(padT + chartH).toFixed(1)} L${pts[0].x.toFixed(1)},${(padT + chartH).toFixed(1)} Z`;

    const gridLines = [0, 0.25, 0.5, 0.75, 1]
      .map((f) => {
        const y = padT + chartH * (1 - f);
        const label = Math.round(maxVal * f);
        return `
          <line x1="${padL}" y1="${y.toFixed(1)}" x2="${width - padR}" y2="${y.toFixed(1)}" stroke="#e2e8f0" stroke-dasharray="3 3" />
          <text x="${padL - 8}" y="${(y + 4).toFixed(1)}" text-anchor="end" font-size="11" fill="#64748b">${label}</text>
        `;
      })
      .join("");

    const xLabels = data
      .map((d, i) => {
        const x = padL + i * stepX;
        return `<text x="${x.toFixed(1)}" y="${height - 10}" text-anchor="middle" font-size="11" fill="#64748b">${d.label}</text>`;
      })
      .join("");

    const dotsCreated = createdPts
      .map((p, i) => `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.5" fill="#1D4ED8" stroke="#fff" stroke-width="1.5"><title>${data[i].label}: ${data[i].created} created</title></circle>`)
      .join("");

    const dotsResolved = resolvedPts
      .map((p, i) => `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="3.5" fill="#16A34A" stroke="#fff" stroke-width="1.5"><title>${data[i].label}: ${data[i].resolved} resolved</title></circle>`)
      .join("");

    return `
      <svg viewBox="0 0 ${width} ${height}" style="width:100%;height:auto;display:block;">
        <defs>
          <linearGradient id="cdBlueArea" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#1D4ED8" stop-opacity="0.22" />
            <stop offset="100%" stop-color="#38BDF8" stop-opacity="0.02" />
          </linearGradient>
        </defs>
        ${gridLines}
        <path d="${toArea(createdPts)}" fill="url(#cdBlueArea)" />
        <path d="${toLine(createdPts)}" fill="none" stroke="#1D4ED8" stroke-width="2.5" stroke-linejoin="round" />
        <path d="${toLine(resolvedPts)}" fill="none" stroke="#16A34A" stroke-width="2.2" stroke-dasharray="5 3" stroke-linejoin="round" />
        ${dotsCreated}
        ${dotsResolved}
        ${xLabels}
      </svg>
      <div style="display:flex;gap:16px;justify-content:flex-end;margin-top:6px;font-size:12px;color:#64748b;">
        <span><i style="display:inline-block;width:10px;height:10px;border-radius:3px;background:#1D4ED8;margin-right:5px;"></i>Complaints Received</span>
        <span><i style="display:inline-block;width:10px;height:10px;border-radius:3px;background:#16A34A;margin-right:5px;"></i>Resolved</span>
      </div>
    `;
  },

  renderDonut(items, colorMap, centerLabel = "Total") {
    const total = items.reduce((acc, i) => acc + (i.count || 0), 0);
    if (!total) return `<div class="empty-state">No data yet.</div>`;
    const r = 56;
    const cx = 74;
    const cy = 74;
    const circ = 2 * Math.PI * r;
    let offset = 0;

    const slices = items
      .filter((i) => i.count > 0)
      .map((i) => {
        const len = (i.count / total) * circ;
        const seg = `<circle r="${r}" cx="${cx}" cy="${cy}" fill="transparent"
          stroke="${colorMap[i.name] || "#1D4ED8"}" stroke-width="18"
          stroke-dasharray="${len.toFixed(2)} ${(circ - len).toFixed(2)}"
          stroke-dashoffset="${(-offset).toFixed(2)}"
          transform="rotate(-90 ${cx} ${cy})" />`;
        offset += len;
        return seg;
      })
      .join("");

    const legend = items
      .map(
        (i) => `
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;font-size:12.5px;">
          <span style="display:flex;align-items:center;gap:7px;">
            <i style="width:9px;height:9px;border-radius:3px;background:${colorMap[i.name] || "#1D4ED8"};display:inline-block;"></i>
            ${i.name}
          </span>
          <strong>${i.count}</strong>
        </div>`
      )
      .join("");

    return `
      <div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap;">
        <svg width="148" height="148" viewBox="0 0 148 148" style="flex-shrink:0;">
          <circle r="${r}" cx="${cx}" cy="${cy}" fill="transparent" stroke="#f1f5f9" stroke-width="18" />
          ${slices}
          <text x="${cx}" y="${cy - 2}" text-anchor="middle" font-size="22" font-weight="800" fill="#101828">${total}</text>
          <text x="${cx}" y="${cy + 15}" text-anchor="middle" font-size="11" fill="#64748b">${centerLabel}</text>
        </svg>
        <div style="flex:1;min-width:130px;display:flex;flex-direction:column;gap:8px;">
          ${legend}
        </div>
      </div>
    `;
  },

  renderBars(items, colorFn) {
    if (!items || !items.length) return `<div class="empty-state">No records yet.</div>`;
    const max = Math.max(1, ...items.map((i) => i.count || 0));
    return `
      <div class="bar-list">
        ${items
          .map((item, idx) => {
            const pct = Math.round(((item.count || 0) / max) * 100);
            const color = typeof colorFn === "function" ? colorFn(item, idx) : colorFn || "#1D4ED8";
            return `
              <div>
                <div class="bar-row-head">
                  <span style="font-weight:600;color:#334155;">${item.name || item.area}</span>
                  <span style="color:#64748b;font-weight:600;">${item.count}</span>
                </div>
                <div class="bar-track">
                  <div class="bar-fill" style="width:${pct}%;background:${color};"></div>
                </div>
              </div>`;
          })
          .join("")}
      </div>
    `;
  },
};
