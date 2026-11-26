import { useLatestDetection, type CheckKey, type LatestDetection } from '../../api/detection'
import { missingLabel, useIndustry } from '../../api/industry'

const MIN_STALE_MS = 3000
const MAX_STALE_MS = 15000
const RED = '#f87171'
const LIME = '#b5f23d'
const GOLD = '#e8c547'
const AMBER = '#fbbf24'
const GREY = '#c4cbc5'

type Table = NonNullable<LatestDetection['tables']>[number]

/** Intersection over union of two [x0, y0, x1, y1] boxes. */
function overlap(a: number[], b: number[]) {
  const iw = Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0]))
  const ih = Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]))
  const inter = iw * ih
  const union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
  return union > 0 ? inter / union : 0
}

const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`

/** A filled label whose bottom-left corner is at (x, y). */
function Label({ x, y, text, font, colour }: { x: number; y: number; text: string; font: number; colour: string }) {
  return (
    <g>
      <rect x={x} y={y - font - 4} width={text.length * font * 0.58 + 10} height={font + 6} fill={colour} rx={3} />
      <text x={x + 5} y={y - 3} fontSize={font} fontWeight={700} fill="#06120b" fontFamily="Inter, system-ui, sans-serif">
        {text}
      </text>
    </g>
  )
}

/** The table rule's progress, at the top of the table zone: nobody there + items left = timer running. */
function TableBadge({ table: t, x, y, font }: { table: Table; x: number; y: number; font: number }) {
  const text =
    t.state === 'occupied' ? `${t.name}: guests seated`
    : t.state === 'clear' ? `${t.name}: clear`
    : t.state === 'waiting' ? `${t.name}: not cleared ${mmss(t.waited_s)} / ${mmss(t.limit_s)}`
    : `${t.name}: NOT CLEARED ${mmss(t.waited_s)}`
  const colour = t.state === 'not_cleared' ? RED : t.state === 'waiting' ? AMBER : LIME
  const width = text.length * font * 0.58 + 10
  return (
    <g data-testid="detection-table" data-state={t.state}>
      <Label x={Math.max(0, x - width / 2)} y={Math.max(font + 6, y - 4)} text={text} font={font} colour={colour} />
    </g>
  )
}

/** Boxes drawn over the live video. The SVG uses the frame's own size as its viewBox and
 * "meet" scaling, which lines up exactly with the <img>'s object-contain.
 * Boxes are hidden once older than ~2.5 analysis intervals (a busy GPU analyses less often). */
export default function DetectionOverlay({ cameraId, analysesPerSecond }: { cameraId: number; analysesPerSecond: number }) {
  const { data } = useLatestDetection(cameraId, true)
  const { data: industry } = useIndustry()
  const staleMs = Math.min(MAX_STALE_MS, Math.max(MIN_STALE_MS, 2500 / Math.max(analysesPerSecond, 0.1)))
  if (!data || data.age_ms > staleMs) return null

  const stroke = Math.max(2, data.width / 320)
  const font = Math.max(12, data.width / 45)

  return (
    <svg
      className="pointer-events-none absolute inset-0 h-full w-full"
      viewBox={`0 0 ${data.width} ${data.height}`}
      preserveAspectRatio="xMidYMid meet"
      aria-label="Detections"
      role="img"
    >
      {data.objects?.map((o, i) => {
        const [x0, y0, x1, y1] = o.box
        return (
          <g key={`o${i}`} data-testid="detection-object">
            <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} fill="none" stroke={GOLD} strokeWidth={stroke * 0.75} rx={stroke} />
            <Label x={x0} y={y0 - 2} text={o.label} font={font * 0.8} colour={GOLD} />
          </g>
        )
      })}
      {data.tables?.map((t) => (
        <TableBadge key={t.zone_id} table={t} x={t.anchor[0] * data.width} y={t.anchor[1] * data.height} font={font} />
      ))}
      {data.counters?.map((c) => {
        const [lx, ly0, ly1] = c.line
        const x = lx * data.width
        const top = ly0 * data.height
        const text = `${c.kind.toUpperCase()} ${c.total} · ${c.per_minute}/min`
        const width = text.length * font * 0.58 + 10
        return (
          <g key={`count-${c.zone_id}`} data-testid="detection-counter" data-total={c.total}>
            {/* The counting line: gold while a bag is on it. */}
            <line x1={x} y1={top} x2={x} y2={ly1 * data.height} stroke={c.passing ? GOLD : LIME} strokeWidth={stroke * 1.5} strokeDasharray={`${stroke * 3} ${stroke * 2}`} />
            <Label x={Math.max(0, Math.min(x - width / 2, data.width - width))} y={Math.max(font + 6, top - 4)} text={text} font={font} colour={LIME} />
          </g>
        )
      })}
      {data.vehicles?.map((v, i) => {
        const [x0, y0, x1, y1] = v.box
        return (
          <g key={`v${i}`} data-testid="detection-vehicle" data-kind={v.kind ?? ''}>
            <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} fill="none" stroke={GOLD} strokeWidth={stroke} rx={stroke * 2} />
            {/* Its type when labelled ("TANKER 98%"; at a hopper bay the visit's vote, no %), else just TRUCK. */}
            <Label x={x0} y={y0 + font + 9} font={font * 0.8} colour={GOLD}
              text={v.kind_label ? `${v.kind_label.toUpperCase()}${v.kind_score ? ` ${Math.round(v.kind_score * 100)}%` : ''}` : v.label.toUpperCase()} />
          </g>
        )
      })}
      {data.doors?.map((d) => {
        // Bus door: the counting line across the doorway, and how many crossed it each way.
        const [lx0, ly, lx1] = d.line
        const y = ly * data.height
        const parts = [d.counts_in ? `IN ${d.boarded}` : null, d.counts_out ? `OUT ${d.alighted}` : null].filter(Boolean)
        const text = `${d.name}: ${parts.join(' · ')}`
        return (
          <g key={`door-${d.zone_id}`} data-testid="detection-door" data-boarded={d.boarded} data-alighted={d.alighted}>
            <line x1={lx0 * data.width} y1={y} x2={lx1 * data.width} y2={y} stroke={LIME} strokeWidth={stroke * 1.5} strokeDasharray={`${stroke * 3} ${stroke * 2}`} />
            <Label x={lx0 * data.width} y={Math.max(font + 6, y - 6)} text={text} font={font} colour={LIME} />
          </g>
        )
      })}
      {data.driver?.box && data.driver.state !== 'awake' && (() => {
        // Drowsiness signs on the driver (bus fleet): red while eyes are closed, amber for a yawn or head down.
        const d = data.driver
        const [x0, , , y1] = d.box!
        const text =
          d.state === 'eyes_closed' ? `EYES CLOSED ${d.seconds.toFixed(1)}s`
          : d.state === 'yawning' ? 'YAWNING'
          : d.state === 'head_down' ? 'HEAD DOWN'
          : 'Face: unobservable'
        const colour = d.state === 'eyes_closed' ? RED : d.state === 'unobservable' ? GREY : AMBER
        return (
          <g data-testid="detection-driver" data-state={d.state}>
            <Label x={x0} y={Math.max(font + 6, y1 - 8)} text={text} font={font} colour={colour} />
          </g>
        )
      })()}
      {data.bays?.map((b) => {
        // Empty -> truck in the bay (timer to the unload time) -> counted (lime) until it drives off.
        const text =
          b.state === 'empty' ? `${b.name}: empty · ${b.total} unloaded`
          : b.state === 'truck' ? `${b.name}: truck ${mmss(b.still_s)} / ${mmss(b.unload_min_s)}${b.seen ? '' : ' (hidden)'}`
          : `${b.name}: UNLOADING ${mmss(b.seconds)} · #${b.total}${b.kind_label ? ` · ${b.kind_label}` : ''}`
        const colour = b.state === 'truck' ? AMBER : LIME
        const width = text.length * font * 0.58 + 10
        return (
          <g key={`bay-${b.zone_id}`} data-testid="detection-bay" data-state={b.state} data-total={b.total}>
            <Label x={Math.max(0, Math.min(b.anchor[0] * data.width - width / 2, data.width - width))} y={Math.max(font + 6, b.anchor[1] * data.height - 4)} text={text} font={font} colour={colour} />
          </g>
        )
      })}
      {data.zone_states?.map((z) => {
        const text =
          z.state === 'problem' ? `${z.label.toUpperCase()} ${mmss(z.seconds)}` : z.state === 'clear' ? `${z.name}: clear` : `${z.name}: checking…`
        const colour = z.state === 'problem' ? RED : z.state === 'clear' ? LIME : AMBER
        const width = text.length * font * 0.58 + 10
        const x = Math.max(0, z.anchor[0] * data.width - width / 2)
        const y = Math.max(font + 6, z.anchor[1] * data.height - 4)
        return (
          <g key={`${z.rule}-${z.zone_id}`} data-testid="detection-zone-state" data-state={z.state}>
            <Label x={x} y={y} text={text} font={font} colour={colour} />
          </g>
        )
      })}
      {data.intrusions?.map((t, i) => {
        const [x0, y0, x1, y1] = t.box
        const pad = stroke * 3
        const below = y1 + pad + font + 6
        return (
          <g key={`in${i}`} data-testid="detection-intrusion">
            <rect x={x0 - pad} y={y0 - pad} width={x1 - x0 + 2 * pad} height={y1 - y0 + 2 * pad} fill="none" stroke={RED} strokeWidth={stroke * 2} strokeDasharray={`${stroke * 4} ${stroke * 2}`} rx={stroke * 2} />
            {/* Under the person, or inside the box's bottom when they reach the bottom of the picture. */}
            <Label x={x0 - pad} y={below <= data.height ? below : y1 - pad} text={`IN DANGER ZONE ${Math.floor(t.seconds)}s`} font={font} colour={RED} />
          </g>
        )
      })}
      {data.persons.map((p, i) => {
        const missing = (Object.entries(p.checks) as [CheckKey, { state: string }][]).filter(([, c]) => c.state === 'violation').map(([k]) => k)
        // Someone in a danger zone is not "OK", even with all their PPE: the red danger marker says it all.
        if (!missing.length && data.intrusions?.some((t) => overlap(t.box, p.box) > 0.7)) return null
        if (Object.keys(p.checks).length === 0) {
          // No worker checks on this camera (e.g. only counting or zone rules): a plain box, never "OK".
          const [bx0, by0, bx1, by1] = p.box
          return (
            <g key={i} data-testid="detection-person" data-violations="">
              <rect x={bx0} y={by0} width={bx1 - bx0} height={by1 - by0} fill="none" stroke={GREY} strokeWidth={stroke * 0.75} strokeDasharray={`${stroke * 2} ${stroke * 2}`} rx={stroke * 2} />
            </g>
          )
        }
        const colour = missing.length ? RED : LIME
        const [x0, y0, x1, y1] = p.box
        const labels = missing.length ? missing.map((k) => missingLabel(industry, k)) : ['OK']
        // Checks the pack wants reported when they can't be judged (seat belt hidden): grey, after the others.
        const unobservable = (industry?.ppe_checks ?? [])
          .filter((c) => c.show_unobservable && p.checks[c.key]?.state === 'unknown')
          .map((c) => `${c.item}: unobservable`)
        return (
          <g key={i} data-testid="detection-person" data-violations={missing.join(',')} data-unobservable={unobservable.join(',')}>
            <rect x={x0} y={y0} width={x1 - x0} height={y1 - y0} fill="none" stroke={colour} strokeWidth={stroke} rx={stroke * 2} />
            {labels.map((text, j) => (
              <Label key={text} x={x0} y={y0 + (j + 1) * (font + 6) + 3} text={text} font={font} colour={colour} />
            ))}
            {unobservable.map((text, j) => (
              <Label key={text} x={x0} y={y0 + (labels.length + j + 1) * (font + 6) + 3} text={text} font={font} colour={GREY} />
            ))}
          </g>
        )
      })}
    </svg>
  )
}
