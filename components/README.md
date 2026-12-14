# Components

Each component is defined by what it does, not by how one style draws it. A style file decides the drawing.

- Card: a titled block of content. It must keep its title, body and any action visible in every style.

- Chart: a bar chart with labelled values. It must keep the same values in every style, and expand from zero on scroll where the style allows it.

- Checklist: a list of items the user can tick. It must show a progress count such as 0/7, and its state is session-only unless the user asks for saved state.

- Button: an action such as Copy. It must show success feedback after it is tapped, such as "已复制 ✓" for about 1.8 seconds.

- Navigation: a list of sections. It must highlight the section currently in view.
