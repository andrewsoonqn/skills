# Make invisible behavior visible

Build a temporary view outside the product repo when it materially improves understanding. Prefer existing Show UI components that fit the available recording environment. Compose them freely or create a bespoke view when the catalog falls short. Calling `show_ui` presents UI to the user directly. Component reuse during recording does not require that call.

Choose a view around the question. Possibilities include:

- **API or migration.** Put the original record, attempted change, actual response, and independent read together. Highlight only changed cells.
- **Background jobs or caching.** Lay out attempts, retry delays, or cache hits on a timeline using measured times.
- **Synchronization or permissions.** Show actual sessions side by side. Link matching events by message or request ID.
- **CLI, algorithm, or agent orchestration.** Pair the command with affected files, step through recorded state changes, or draw dependencies from execution events.

A temporary view can operate the real system or replay captured observations. Label replay when it could be mistaken for live activity. Keep source observations available for judgment. A view that simply echoes submitted values cannot establish what was saved.

When the question concerns the product's appearance or interaction, preserve the actual product capture. A custom display of internal events can add context but cannot establish what the user saw. Remove disposable scaffolding after capture while retaining the evidence.

## Reusing T3's catalog outside chat

For a standalone web capture, import `localCatalog` from the T3 checkout's `apps/web/src/components/chat/uiCompositionCatalog.tsx` and use the checkout's installed React and OpenUI dependencies. A disposable browser entry can mount the following in a page with a root element.

```tsx
import "@openuidev/react-ui/layered/styles/index.css"
import { Renderer } from "@openuidev/react-lang"
import { createRoot } from "react-dom/client"

createRoot(document.getElementById("root")!).render(
  <Renderer response={composition} library={localCatalog}
    toolProvider={null} publishObservability={false} />
)
```

Build `composition` from observed data using OpenUI Lang. A Bun browser IIFE build can resolve `~/lib/cardRegions` to `apps/web/src/lib/cardRegions.ts` and define `import.meta.env` as `{}` and `import.meta.url` as `document.baseURI`. Load both emitted CSS and JS. Local tab switching works without chat. For operations that require a backend, wire real actions and verify their effects independently.
