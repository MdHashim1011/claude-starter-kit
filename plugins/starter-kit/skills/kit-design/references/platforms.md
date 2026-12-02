# Platforms

## iOS / iPadOS / macOS (Apple Human Interface Guidelines essentials)
- Prefer native controls and navigation (tab bar for 3–5 top-level sections, navigation stacks, sheets). Do not reinvent system components.
- Clarity, deference to content, depth through layering rather than decoration.
- Typography: the system font (SF Pro) with Dynamic Type text styles. Test the largest accessibility sizes; layouts must reflow, not truncate.
- Touch targets ≥ 44×44 pt. Respect safe areas, the Home indicator and the Dynamic Island.
- Semantic system colours that adapt to light/dark and increased contrast. Never rely on colour alone.
- SF Symbols for icons, matched to text weight. VoiceOver labels on every control.
- Motion: native transitions; honour Reduce Motion and Reduce Transparency.
- SwiftUI: system styles first (`.buttonStyle`, `List`, `Form`); avoid hard-coded frames that break Dynamic Type.

## Android (Material 3 essentials)
- Material components and dynamic colour (tonal palettes from the user's wallpaper) where suitable; one primary action per screen (FAB only when it is truly primary).
- Touch targets ≥ 48×48 dp; handle edge-to-edge display and system bars; support predictive back.
- Type scale in sp; test at 200% font scale. TalkBack content descriptions on every control.
- Compose: `MaterialTheme` tokens; no hard-coded colours or dimensions in composables.

## Cross-platform (Flutter, React Native)
- Follow each platform's conventions for navigation, back behaviour and controls unless the brand system deliberately unifies them.
- Test on a small phone (375 pt / 360 dp), in landscape, with the largest text size, and in dark mode.

## Desktop apps
- Keyboard-first: shortcuts, menu bar or command palette, visible focus. Dense but legible (13–14 px minimum UI text).
- Resizable windows: define minimum sizes and reflow; no fixed pixel canvases.
