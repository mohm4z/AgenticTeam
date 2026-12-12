---
name: explainer-graphic
description: Create visual infographics using real-world analogies. Use when the user asks for an explainer graphic, infographic, visual explanation, or graphic that explains one complex concept.
triggers:
  - explainer graphic
  - make an infographic
  - explain this visually
  - create a graphic
---

# Explainer Graphic

Create clear, compelling infographics that explain complex topics through universal real-world analogies. Find the strongest analogy first, map the concept to it, and then create a complete visual brief.

## In this project

- When a graphic is owed and its limits are `.factory/docs/rule-details/how-work-is-done.md` «Answers»: one concept, at most fifty words on the graphic, each language on its own line, no copyrighted characters.
- It is an argument made out of an analogy, not a diagram of what the system already is (that is a drawing of a fact).
- Drawn inline in the chat: the slide ratio at the pane's width, and the palette is the theme's CSS variables, not literal hex. Beside a closing answer the graphic alone is returned and the answer keeps its own parts.

## Workflow

### Step 1: Find the Killer Analogy

Search these categories for the strongest fit:

| Category | Example analogies | Best for |
|---|---|---|
| Everyday life | Kitchen, closet, mailbox, filing cabinet, remote control | Organization, storage, interfaces |
| Jobs and roles | Receptionist, translator, librarian, bouncer, air traffic controller | Routing, filtering, managing |
| Construction | Blueprint, foundation, scaffolding, plumbing, wiring | Architecture, infrastructure |
| Cooking | Recipe, ingredients, oven, blender, mise en place | Processes, combining inputs |
| Sports | Playbook, coach, referee, training camp, relay race | Strategy, teamwork, handoffs |
| Gaming | Skill tree, inventory, quest log, respawn, power-ups | Progression, upgrades, systems |
| Nature | Root system, beehive, food chain, ecosystem, seasons | Networks, hierarchies, cycles |
| Familiar products | Swiss army knife, streaming queue, GPS navigation | Multi-tool, curated content, routing |

#### Analogy selection criteria

- It clicks in under three seconds.
- A 10-year-old can understand it.
- It maps cleanly to at least three parts of the concept.
- It is fresh and avoids tired comparisons.

### Step 2: Map the Analogy

Complete this framework:

| Real concept | Analogy equivalent | Visual element | Why the mapping works |
|---|---|---|---|
| Part 1 | Analogy part | What to show | Connection |
| Part 2 | Analogy part | What to show | Connection |
| Part 3 | Analogy part | What to show | Connection |
| Part 4 | Analogy part | What to show | Connection |

Every important part of the concept must map naturally. If a major piece does not map cleanly, choose a better analogy.

### Step 3: Choose a Layout

| Layout | Structure | Best for |
|---|---|---|
| Split panel | Two halves side by side | Comparisons, before and after, concept versus analogy |
| Circular flow | Elements in a circle with arrows | Cycles, feedback loops, recurring processes |
| Stacked steps | Vertical sequence | Processes, hierarchies, funnels |
| Comparison grid | 2x2 or 3x3 cards | Feature comparisons, category breakdowns |
| Before and after | Old way on left, new way on right | Transformations, upgrades, improvements |
| Pyramid | Layers building from a base | Foundations and priority levels |
| Hub and spoke | Central element with branches | One-to-many relationships and ecosystems |
| Timeline | Left-to-right progression | Evolution, history, sequential steps |

### Step 4: Produce the Visual Brief

Include all of the following.

#### Graphic title

One punchy line, no more than eight words.

#### Dimensions

Choose one:

- Social post: 1080x1080
- Infographic: 1080x1920
- Slide: 1920x1080
- Blog graphic: 800x1200

#### Color palette

Provide hexadecimal colors for:

- Background
- Primary
- Accent
- Main text
- Secondary text

#### Layout description

Describe the placement and relative size of every major element on the canvas.

#### Sections

For every section, provide:

- **Label:** Section name
- **Analogy visual:** A specific drawable scene or object
- **Real meaning:** What it represents
- **Text overlay:** One or two short lines
- **Icon or emoji:** One supporting marker

#### Connection lines

Specify:

- Style: solid, dashed, curved, or dotted
- Color
- Optional label
- Direction of flow

#### Key insight callout

Provide one highlighted sentence containing the main takeaway. Make it visually distinct through size, weight, color, or border treatment.

#### Image-generation prompt

When an image-generation tool is available, finish with a production-ready prompt that includes the composition, visual style, palette, dimensions or aspect ratio, required objects, typography constraints, and the instruction to avoid unnecessary empty space.

## Output Format

Return the result in this order:

1. Chosen analogy and one-sentence rationale
2. Analogy mapping table
3. Selected layout and rationale
4. Complete visual brief
5. Final on-graphic copy, with total word count
6. Image-generation prompt
7. Accessibility alt text

## Rules

- Use universal analogies, not niche references.
- Keep all on-graphic text to 50 words or fewer.
- Give every section a meaningful visual element.
- Ensure the visual story remains understandable without relying on body text.
- Explain only one main concept per graphic.
- Split broad topics into multiple graphics.
- Prefer simple analogies over clever but forced ones.
- Do not use copyrighted characters, logos, or distinctive branded visual styles unless the user provides them and has permission.
