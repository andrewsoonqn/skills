# Hackathon UI kit

Use the existing product system first. For a new desktop web demo without one, start with Saga's neutral dark surfaces, Instrument Sans for headings and controls, and a shared radius scale. Keep semantic roles (background, foreground, muted, border, primary, destructive) stable. Swap palette and type together when the brief points elsewhere. These are defaults, not Andrew's universal preferences.

| Decision | Starting point | When to depart |
| --- | --- | --- |
| Repeated controls | Use the product or registry button and stepper; check focus and keyboard behavior. | Replace a primitive only when it cannot express the required interaction. |
| Visual identity | Choose one element that explains the decisive interaction. | Saga's HexWaveform suits voice input; a journal or study app need not have a waveform. |
| Density and type | Use the same hierarchy for the same content role in every state. | A reading surface can use a different reading face without restyling its controls. |
| Motion | Animate a meaningful state change; compare before and after in the same frame. | Drop motion if it hides the result or delays the next action. |

Test the defaults on one screen with representative data before extracting anything into a library. Keep a custom component local until a second use needs the same behavior.

Source: Saga at `d6401f9`, `app/layout.tsx`, `app/globals.css`, `components/ui/`, and `components/saga/`. The Devin frontend report covers 27 relevant transcripts out of 30 candidates and does not include Saga. The personal-site report records choosing parts from different variants, not adopting one palette across products.
