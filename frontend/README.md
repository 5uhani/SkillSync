# SkillSync — Frontend

React + Tailwind CSS frontend for the SkillSync use case (login + Employee /
SME / Manager dashboards).

## Setup

```bash
npm install
npm run dev
```

Then open http://localhost:5173. Sign in with any email/password (auth is
stubbed — see below) and pick a role in the "Log in as" selector.

## Structure

```
src/
  context/AuthContext.jsx     — holds the logged-in user's role (stubbed, no backend yet)
  components/
    ProtectedRoute.jsx        — route guard, redirects to /login if role doesn't match
    TopBar.jsx                — sticky header on every dashboard: brand, role badge, user, sign out
    StatCard.jsx              — glass stat card: icon tile, big number, sparkline or ring
    Sparkline.jsx             — smooth SVG sparkline with a gradient area (prop: data)
    TickMeter.jsx             — progress meter drawn as a ruler of ticks
    Podium.jsx                — 1st / 2nd / 3rd podium cards (used for top SMEs by impact score)
    Logo.jsx, Icons.jsx       — brand mark and a small inline icon set (no icon dependency)
    SkillBarChart.jsx         — grouped bar chart, your proficiency vs market demand (prop: data),
                                with a hover tooltip showing the gap
  pages/
    Login.jsx                 — credentials + role dropdown, routes to /dashboard/:role
    EmployeeDashboard.jsx     — skills vs market demand chart, enrolled skills + progress,
                                in-demand skills → SMEs (ranked by impact score) → request training
    SMEDashboard.jsx          — volunteer status, request notifications, accept / decline / claim,
                                filters by skill + priority, mentee tracking, assignment history, impact score
    ManagerDashboard.jsx      — scoped to the manager's own department/location:
                                  • Heatmap & Drilldown: location/dept skill-desert heatmap with a
                                    Location -> Department -> Skill Gap -> Person drilldown
                                  • Gap Analysis: current state vs. future project state per skill,
                                    with training hours needed to close each gap
                                  • Roadmap & OKRs: set target skills (current/expected level +
                                    deadline) per employee, and track OKR key results
                                  • Validations: approve/reject employee-claimed skills
                                Also has a "Download report (PDF)" button (client-side via jsPDF)
                                that exports the gap analysis, roadmap, and OKRs as a PDF.
    AdminDashboard.jsx        — global admin view, gated to the `admin` role:
                                  • Overview: active employees/SMEs, cataloged courses, and a
                                    derived org-wide skill gap health score
                                  • Course Catalog: table of all courses with an "Add new course"
                                    modal and per-row delete (with a confirm step)
                                  • User Skill Governance: searchable employee directory; selecting
                                    an employee shows their skill matrix as editable 1–5 level bars
                                    so an admin can override a misaligned self-assessment
                                  • Reporting & Export: downloads skill growth, bottleneck analysis,
                                    and audit log reports as PDF (jsPDF) or Excel-compatible CSV
                                Every override and catalog change should hit an audit-log endpoint
                                server-side; the mock activity feed shows the shape of that.
  App.jsx                     — router + auth provider wiring
```

## Wiring up the real backend

Everything marked `// TODO` in the pages is a stub. In particular:

- `AuthContext.login()` currently trusts whatever role the client picks in
  the dropdown. Replace it with a real `POST /api/auth/login` call, and have
  the **server** return the user's role — never trust a client-selected role
  for RBAC.
- `EmployeeDashboard`, `SMEDashboard`, `ManagerDashboard` all use hardcoded
  sample data at the top of the file. Replace those arrays with `useEffect` +
  `fetch` (or React Query) calls to your backend once the API is ready.
- `ManagerDashboard`'s `ORG` object is a stand-in for `GET /api/manager/:id/scope`
  + `/heatmap`. The **server** must scope this to the manager's own
  department/location — the client should never be trusted to filter it.
  `roadmap` and `okrs` state should be wired to `POST/PATCH /api/roadmap` and
  `/api/okrs` respectively so target skills and OKR progress persist.
- `SkillBarChart` takes `data` as an array of `{ label, you, market }` (both
  values 0–100) so it can be swapped in with real per-employee data with no
  changes to the chart code itself.
- On the employee dashboard, an SME's **impact score** for a course is the
  number of people they've trained on it (`trained: { Java: 42, ... }`). The
  "Request training" button is stubbed — wire it to
  `POST /api/training-requests { smeId, skill }`. Requests are tracked per
  SME *and* course, so requesting Java from someone doesn't mark their Python
  as requested.

## SME dashboard flow

- **Requests** come in two kinds: *direct* (a learner picked this SME — the SME
  can **Accept** or **Decline**) and *open* (broadcast to every volunteering SME
  with matching expertise — the first to **Claim** it gets the session).
- Accepting / claiming turns the request into a **mentee** with a session
  counter (2 sessions per level gained). Once all sessions are logged the SME
  can **Mark leveled up**, which adds one to that course's count and so to the
  **impact score**. Declined and completed assignments land in **history**.
- **Volunteer status** off = no open requests shown or notified, and Accept /
  Claim are disabled. Declining a direct request still works.
- Everything is local state for now. Endpoints to wire up are marked `// TODO`
  in `SMEDashboard.jsx`. The server should own the claim race (reject a claim
  if another SME got there first) and the impact-score increment.
- The employee dashboard's "Request training" button and this dashboard aren't
  connected yet — that link is the `POST /api/training-requests` call.

## Design system

The UI is a dark "cosmos" theme: deep-space background with a starfield, frosted-glass
cards, violet primary actions and mint/amber/coral status colours.

- **Tokens** live in `tailwind.config.js`. The names are unchanged from the old light theme, but
  the meaning shifted: `ink` is now the light *text* colour, `sand` the deep background,
  `jade` mint (good / on track), `sky` cyan (near target — was `jadelight`), `iris` violet
  (primary action), `line` / `panel` translucent white hairlines, `modal` an opaque panel.
- **Shared classes** live in `src/index.css`: `.card`, `.card-iris` (the one glowing card in a
  row), `.btn-primary`, `.chip` / `.chip-on`, `.avatar` / `.avatar-gold` / `.avatar-mint`, and the
  `.cosmos` backdrop mounted once in `App.jsx`.
- **Type**: Sora for headings and big numbers, Manrope for everything else.
- **Motion** is limited to three moments (chart bars rising on load, sparklines drawing once,
  podium cards rising when you pick a skill) and is switched off under `prefers-reduced-motion`.
- The sparklines on stat cards use sample `trends` arrays marked `// TODO` in each page — wire
  them to a real history endpoint.

## Notes

- `tailwind.config.js` sets `amber` to a single colour, which removes Tailwind's
  `amber-100`…`amber-900` shades. Classes like `bg-amber-100` silently produce
  no CSS. Use `bg-amber/20` etc., or add a real `amber` palette to the config.

- Chart is hand-drawn SVG for now. If you want animated transitions or
  richer tooltips, swap in Recharts or Chart.js (both listed in the use
  case's suggested stack) — `SkillBarChart.jsx` is the only file that would
  change.
- Colors are defined as Tailwind theme tokens in `tailwind.config.js`
  (`ink`, `jade`, `sky`, `iris`, `amber`, `coral`, `sand`) so they stay
  consistent across new components.
