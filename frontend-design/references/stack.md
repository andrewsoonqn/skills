# Frontend Web Stack

Defaults for new web frontends. Preserve an existing project's established stack unless the task explicitly calls for changing it. Add a library only when the application actually has the concern it addresses.

## UI Defaults

- Default to dark mode unless otherwise requested. For a greenfield web app without a design system, start with neutral dark surfaces, Instrument Sans for headings and controls, and stable semantic color tokens (`--background`, `--foreground`, `--muted`, `--border`, `--primary`, `--destructive`).
- Target desktop unless mobile is explicitly requested. Do not add mobile-specific layouts, navigation, breakpoints, or mobile verification by default. Preserve existing responsive behavior when modifying an established project.
- Avoid unnecessary secondary labels and descriptions. Let the layout do the explaining.

## Default Frontend Stack

- Core: React, TypeScript, Vite. For content-heavy sites or apps needing SSR or SEO, pick an appropriate React framework instead of client-rendered Vite.
- Components and styling: shadcn/ui with Tailwind CSS.
- Routing and server state: TanStack Router and TanStack Query.
- Forms and validation: React Hook Form and Zod.
- Testing: Vitest, React Testing Library, Playwright.
