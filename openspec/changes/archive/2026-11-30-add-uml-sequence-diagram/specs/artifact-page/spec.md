## ADDED Requirements

### Requirement: Head strip
An artifact type MAY declare a head strip: a row of its drawing that stays visible at the top of the drawing frame while the page scrolls vertically past it, at the frame's current zoom and horizontal scroll, drawn with the row's own roles. A type that declares none SHALL draw as before.

#### Scenario: Row kept in view
- **WHEN** a type declares its participant heads as the head strip and the viewer scrolls the page below them
- **THEN** the heads stay at the top of the drawing frame, under the page head, aligned with the drawing beneath at the current zoom

#### Scenario: Horizontal scroll and zoom followed
- **WHEN** the viewer scrolls the frame sideways or zooms while the strip is shown
- **THEN** the strip moves and scales with the drawing, and switching Dark mode restyles it with the page

#### Scenario: Types without a strip unchanged
- **WHEN** an ERD or class diagram page is scrolled
- **THEN** no strip appears and the page behaves as before

### Requirement: Keyboard reach of connectors
An artifact type MAY make its connectors reachable by keyboard: each then takes the focus with Tab in drawing order after the nodes, is pinned with Enter or Space as by a click, and shows the focus ring while focused. A type that does not SHALL keep its connectors out of the focus order.

#### Scenario: Connector pinned by keyboard
- **WHEN** a type makes its connectors reachable and the viewer tabs onto one and presses Enter
- **THEN** the connector and the nodes at its ends are pinned, and the focus ring in the mark role surrounds the connector

#### Scenario: Types that do not opt in
- **WHEN** the viewer tabs through an ERD page
- **THEN** the focus moves through the tables and the details rows as before, and never onto a connector in the drawing
