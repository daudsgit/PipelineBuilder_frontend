# VectorShift — Frontend Technical Assessment

A node-based pipeline builder built with **React + ReactFlow + Zustand** on the frontend and **Python/FastAPI** on the backend.

## Running the project

**Frontend** (http://localhost:3000):
```bash
cd frontend
npm i
npm start
```

**Backend** (http://localhost:8000):
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```
> On Windows, if `uvicorn` isn't on PATH: `python -m uvicorn main:app --reload`

---

## Part 1 — Node Abstraction

All nodes are built on a single [`BaseNode`](frontend/src/nodes/baseNode.js) component that owns the shared concerns:

- Card layout: header (icon tile + title + subtitle), dedicated port section, body
- Handle rendering with **pixel-precise positioning** aligned to labelled port rows
- Selection / hover styling driven by a per-node `--node-accent` CSS variable
- Delete button wired to ReactFlow's `deleteElements`

A new node is just configuration plus its body fields — typically ~20 lines:

```jsx
export const FilterNode = ({ id, data, selected }) => {
  const [field, setField] = useNodeField(id, 'field', data?.field || '');
  return (
    <BaseNode id={id} selected={selected} title="Filter" accentColor="#D94F71" icon={Icons.filter}
      inputs={[{ id: 'data', label: 'data' }]}
      outputs={[{ id: 'match', label: 'match' }, { id: 'no-match', label: 'no match' }]}>
      {/* body fields */}
    </BaseNode>
  );
};
```

**Five new nodes** demonstrate the abstraction: **API Call**, **Filter**, **Transform**, **Merge**, and **Note**.

A companion hook, [`useNodeField`](frontend/src/nodes/useNodeField.js), is a drop-in `useState` replacement that also syncs field values into the store — so node contents survive refresh, export/import, and duplication.

## Part 2 — Styling

A hand-rolled design system built on CSS variables (no component framework), with two small utility packages where they beat hand-rolling: **lucide-react** for an optically consistent icon set and **sonner** for toast notifications.

- Light theme inspired by VectorShift's editorial palette; full **dark mode** (toggle in the toolbar, persisted to `localStorage`)
- Space Grotesk for display type, Inter for UI
- Nodes: tinted icon tiles, subtle card gradients, layered shadows, hover lift, accent-glow selection
- Frosted-glass minimap (pannable + zoomable), themed controls, custom edges
- Action feedback via toasts — export/import confirmations, and node deletion with a one-click **Undo** action

## Part 3 — Text Node Logic

- **Auto-resize**: width derives from the longest line, height from the textarea's `scrollHeight` — both grow and shrink as you type
- **`{{ variable }}` handles**: valid JS identifiers inside double curly braces (whitespace tolerated) create labelled handles on the left side. Duplicates are deduplicated; invalid names (e.g. `{{123}}`) are ignored
- `useUpdateNodeInternals` notifies ReactFlow whenever dimensions or handles change so edges stay attached correctly

## Part 4 — Backend Integration

- `submit.js` POSTs `{nodes, edges}` to `POST /pipelines/parse`
- The backend returns `{num_nodes: int, num_edges: int, is_dag: bool}`
- **DAG check**: three-colour (white/grey/black) DFS — a back-edge to a grey node means a cycle
- The response is shown in a styled result modal with a green ✓ / red ✗ for the DAG status
- CORS is configured for `localhost:3000`; backend-unreachable errors are handled gracefully

## Extras

| Feature | How |
|---|---|
| Undo / Redo (50 steps) | `Ctrl+Z` / `Ctrl+Y`, or toolbar buttons |
| Duplicate | `Ctrl+D` on any selection |
| Select all | `Ctrl+A` |
| Multi-select | `Shift+Click` / `Shift+Drag` marquee |
| Delete | `Del` / `Backspace`, node `×` button, edge `×` button |
| Auto-save | Canvas + viewport persist to `localStorage` |
| Export / Import | Pipeline as JSON, with overwrite confirmation |
| Help panel | `?` button — all shortcuts and tips |
| Dark mode | Toolbar toggle, persisted |
| Empty state | Onboarding hints on first load |
