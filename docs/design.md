# Taskora design

Part 02 · Design baseline · [Responsive wireframes](wireframes.html) · [Editable ERD](taskora.drawio) · [Acceptance criteria](context.md)

## Screen map and flows

Use English interface copy for review. The brief leaves this choice open. A shared list is the only primary destination, so a sidebar would duplicate navigation.

- / redirects to /tasks. Check the session before rendering private data. If absent, open /login. A signed-in visitor to /login returns to /tasks.
- /login → labeled email and password → Sign in → /tasks. Allow paste and password managers. Keep the email on failure. Show “Email or password is incorrect” for invalid credentials.
- /tasks → All tasks, newest ID first. The header contains the Taskora wordmark and an account menu with Sign out. Show the title, description preview, status selector, assignee name, deadline and actions for each task. Open the title to view full details.
- New task → default Todo → fill all fields → Create task. Details or row menu → Edit → prefilled form → Save changes. Load users on opening. If loading fails, retain input, disable save and offer Retry. If empty, explain that an account must be seeded.
- Select a status → lock that control during PATCH → replace the row with the server result. On failure keep the prior status and announce the error.
- Row menu → Delete → confirmation with title and ID to distinguish duplicates → Cancel (default focus) or Delete task. Remove only after success. On a stale 404 refresh the list and explain that the task no longer exists.
- Show “Loading tasks…” while fetching, “No tasks yet” when empty, and “Couldn't load tasks” with Retry on failure. Keep New task available in the empty state. Preserve form values on validation errors. Disable duplicate submission and announce success in a polite live region.

## Visual system

**Retro Ambient Minimalism — Vintage Warm.** Keep the wordmark, navigation, forms and task table predominantly monochrome. Use one light primary action per surface. Horizontal dividers separate tasks. Existing wireframes illustrate layout only. The palette and interaction specification below govern Part 06. Keep optional analytics, filters and AI outside the MVP layout.

| Token | Value |
| --- | --- |
| Canvas / secondary background / surface / divider | #09090B / #111113 / #18181B / #27272A |
| Text / secondary / input border | #FAFAFA / #A1A1AA / #78818B |
| Primary and focus / on-primary | #FAFAFA / #09090B |
| Todo / In Progress / Done / danger | #A1A1AA / #FFD080 / #91D9A8 / #FF9494 |
| Type | System sans, 32/40 heading, 16/24 body, 14/20 metadata, weights 400 and 600 |
| Geometry | 4 px base, 8/16/24/32 px gaps, 8 px radius, 44 px minimum controls, 8 px target spacing |

Use shadcn/ui Dialog, AlertDialog, DropdownMenu, Select, Input, Textarea and Button with Lucide Plus, ChevronDown and Ellipsis. Use a native date field. At 800 px and above use a table capped at 1080 px. Below 800 px stack records, keep actions visible, and use a full-width scrolling editor. Stack form fields below 560 px. Check 320, 390, 768, 1024 and 1440 px plus 200% zoom during implementation.

Provide a skip link, semantic headings, visible labels, text status names, accessible action names including task ID, and a 2 px off-white focus outline with 3 px offset. Follow visual tab order. Trap focus inside dialogs, allow Escape and Cancel, restore focus to the trigger or next row after deletion. Link errors to fields and focus the first invalid field or a linked summary for multiple errors. Keep content stationary during ambient movement. Wireframes show static states only.

## Global Cursor-Reactive Ambient UI

Approved interaction concept: **Cursor-Reactive Ambient UI with Magnetic Ambient Spotlight**. Part 02 defines behavior. Implement and profile it in Part 06. The numerical settings below are starting points for tuning.

### Lighting and interaction hierarchy

Use CSS variables for Wine Red (#722F37, upper left), Vintage Gold (#C48A36, upper right), Forest Green (#405B36, lower right) and Primary Black (#09090B). Blend wide radial gradients into transparent edges on a fixed background layer. Start at 18%, 10% and 12% peak opacity respectively on login. Halve these values in the workspace. Keep grain static and barely visible. Use Tailwind for layout and shared CSS for lighting layers.

| Target | Response from lowest to highest emphasis |
| --- | --- |
| Entire viewport, including empty space | Track one diffuse gold-centered, wine-tinted pool over the ambient lighting, fading to transparent by a 360 px radius. Start at 8% peak opacity. Preserve the system cursor. Fade out over 220 ms on exit. |
| Grid | Keep distant 1 px lines at about 1% opacity. Reveal a second gold grid through a soft radial mask within 180 px of the pointer, adding up to 4% locally. |
| Login panel, task table, cards, dialogs, dropdowns and optional AI panel | Start lighting the nearest border within 64 px. Fade with distance from the edge, including inside the panel. Clip the accent to a 1 px border using a mask. Add a faint interior highlight on cards and panels. Keep dimensions fixed. |
| Task rows and navigation items | Clip a local 120 px radial highlight to the hovered surface, behind content. Cap at 5% opacity. Keep labels, icons and rows stationary. |
| Inputs and optional search | Combine proximity border and surface highlights. Give keyboard focus and validation states priority over decorative light. |
| Secondary actions | Use a restrained external glow and internal spotlight with no translation. Keep destructive feedback red with an explicit Delete label. |
| Sign in and New task | Combine proximity attraction, external gold glow and a soft internal highlight. Preserve the monochrome button face and dark label. |

### Magnetic Ambient Spotlight

Measure distance to the fixed button hit area. Begin attraction 40 px outside its edge and smoothly increase strength toward the button. Translate only the inner visual layer toward the pointer, limiting the **total displacement to 4 px**. Return to center as the pointer recedes. Clip the internal spotlight to the face and place the external halo behind it. Keep the outer target, focus ring and adjacent controls fixed. Scale the inner layer to 0.98 while pressed and restore it on release or cancellation. Disabled and pending buttons stay still.

### Part 06 implementation plan

- Use one shared client-side tracker for the active page and portaled overlays. Register one passive pointermove listener. Store the latest viewport coordinates in a ref outside React state. Schedule at most one pending requestAnimationFrame. Smooth toward the target using elapsed time and stop when settled.
- Share viewport coordinates through CSS custom properties on the lighting layer. Convert to local coordinates by subtracting each nearby target's bounding rectangle origin. Measure stable outer elements before writing styles. Cache bounds, invalidate on scroll, resize and layout changes, and update only visible nearby targets. Clear stale highlights when targets change. Avoid a full table scan per frame.
- Use pseudo-elements with pointer-events: none for highlights and masks. Keep decoration behind readable content. Preserve native hit testing. When a dialog opens, suspend reactions on the inert workspace and scope component effects to the active overlay.
- Move background layers slowly with CSS transform and opacity keyframes over 12–24 seconds, alternating with ease-in-out. Use 150–250 ms ease-out transitions for hover, press recovery, feedback and fading. Avoid animating layout, full-screen blur or grain. No animation library, flashing, trails, particles, neon, rainbow lighting or custom cursor.
- Fade and reset on pointer leave, cancellation, window blur or hidden tab. Pause ambient movement when hidden. Cancel frames and remove listeners on unmount or preference changes. Avoid continuous JavaScript work while idle.

### Accessibility and verification

Apply UI UX Pro Max guidance on stable focus, touch alternatives, reduced motion and transform-based animation. Default to static ambient lighting. Enable tracking only for a fine hover-capable pointer with no reduced-motion preference. Ignore touch events on hybrid devices. On touch-only devices or with prefers-reduced-motion: reduce, disable tracking, background drift, attraction and press scaling. Retain static lighting, focus outlines and immediate state feedback. Offer a pause control if continuous ambient motion is enabled.

Part 06 checks:

- Move across empty space, rows and a dialog, then leave the viewport. Verify gradual grid and border response, smooth fade and no residual glow.
- Approach both primary buttons from outside. Verify attraction before hover, displacement at most 4 px, stable edge clicks and no layout shifts.
- Complete login and all task actions with keyboard and touch. Verify focus visibility, 44 px targets, text labels for statuses and errors, and no hover-only actions.
- Check normal text contrast of at least 4.5:1 and focus and essential control contrast of at least 3:1 at peak lighting. Test reduced motion, switching input modes, resizing and scrolling.
- Profile a long task list and repeated dialog opens. Check for duplicate listeners, pointer-driven React renders, idle frame loops and excessive repainting. Simplify grid and surface effects first if needed.

## Responsive wireframes

The top bar keeps the single workspace one click away. Light the upper left with wine, upper right with gold and lower right with green. Keep forms opaque. On mobile use 16 px gutters and full-width form controls. Keep the action footer reachable with the software keyboard open.

```text
Screen       Desktop                                      Mobile
Login        Centered 400 px panel                        Single column
             Taskora / Less Noise. More Focus.             Taskora / tagline
             Email / Password [Show] / [Sign in]           Email / Password [Show] / [Sign in]
Workspace    Taskora                        Account v     Taskora       Account v
             All tasks                     [+ New task]   Tasks        [+ New task]
             Title + preview | Status v | User | Due | …  Title / preview       …
                                                          Status v / User / Due
Create       New task                       [Close]       New task        [Close]
             Title / Description                          Title / Description
             Status v | Deadline / Assignee v             Status v / Due / Assignee v
             [Cancel] [Create task]                       [Cancel] [Create task]
Edit         Edit task / same fields, prefilled           Same stacked editor
             [Cancel] [Save changes]                      [Cancel] [Save changes]
Details      Title / full description / status            Title / full description
             Assignee / deadline / [Close] [Edit]         Status / User / Due / [Edit]
Delete       Delete “Title” (#ID)? / irreversible         Same compact alert
             [Cancel] [Delete task]                       [Cancel] [Delete task]
AI (bonus)   Right drawer / answer / question [Send]      Full screen with [Close]
```

Use the title to open read-only details and Edit to switch the same dialog to editing. Use a labeled Show password toggle with an announced pressed state. Pending login reads “Signing in…” and prevents repeat submission. Use a white primary button, outlined Cancel and red Delete. Pair each status label with an empty, half-filled or checked circle. Keep forms and menus opaque, with a thin divider, 16 px icons and 24 px panel padding on desktop. Search, filters and the AI panel remain optional.

## User flows

```mermaid
flowchart TD
  L[Login] --> A{Credentials valid?}
  A -->|No| E[Explain error and retry] --> L
  A -->|Yes| T[Load all tasks]
  T --> V[Open task details]
  T --> N[New task] --> F[Load users and fill editor]
  V --> U[Edit task] --> F
  F --> C{Valid fields?}
  C -->|No| F
  C -->|Yes| W[POST new or PATCH existing] --> T
  T --> S[Select status] --> P[PATCH status only] --> T
  T --> D{Confirm deletion?}
  D -->|Cancel| T
  D -->|Delete| X[DELETE task] --> T
  T --> O[Account menu sign out] --> B[Expire cookie and clear cache] --> L
```

See [architecture](architecture.md), [database](database.md) and [API contract](api.md).

## Ask Taskora

The Vintage Warm dialog uses a gold assistant icon, role-specific two-column prompts and a secondary group of shared questions. Keep the composer visible while messages scroll. Clear resets local state and cancels pending requests. Closing also drops context. Cards show a status badge, assignee, WIB deadline and a checklist meter only when measured. Opening a card closes chat and restores the existing task details flow. A failed request preserves the draft. Motion respects reduced-motion preferences.
