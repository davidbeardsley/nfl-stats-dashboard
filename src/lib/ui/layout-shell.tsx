import type { ReactNode } from 'react';

interface LayoutShellProps {
  chart: ReactNode;
  footer: ReactNode;
  leftSidebar: ReactNode;
  rightSidebar: ReactNode;
  toolbar: ReactNode;
}

export function LayoutShell({
  chart,
  footer,
  leftSidebar,
  rightSidebar,
  toolbar,
}: LayoutShellProps) {
  return (
    <div className="app-shell">
      <header className="app-shell__toolbar">{toolbar}</header>
      <div className="app-shell__body">
        <aside className="app-shell__sidebar">{leftSidebar}</aside>
        <main className="app-shell__main">{chart}</main>
        <aside className="app-shell__sidebar">{rightSidebar}</aside>
      </div>
      <footer className="app-shell__footer">{footer}</footer>
    </div>
  );
}
