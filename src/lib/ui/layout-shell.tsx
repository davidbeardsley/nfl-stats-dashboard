import type { ReactNode } from 'react';
import { useState } from 'react';

interface LayoutShellProps {
  chart: ReactNode;
  footer: ReactNode;
  leftSidebar: ReactNode;
  leftSidebarName: string;
  rightSidebar: ReactNode;
  rightSidebarName: string;
  toolbar: ReactNode;
}

export function LayoutShell({
  chart,
  footer,
  leftSidebar,
  leftSidebarName,
  rightSidebar,
  rightSidebarName,
  toolbar,
}: LayoutShellProps) {
  const [isLeftSidebarCollapsed, setIsLeftSidebarCollapsed] = useState(false);
  const [isRightSidebarCollapsed, setIsRightSidebarCollapsed] = useState(false);

  return (
    <div className="app-shell">
      <header className="app-shell__toolbar">
        {toolbar}
        <div
          aria-label="Panel controls"
          className="toolbar__actions"
          role="toolbar"
        >
          <button
            aria-controls="left-sidebar"
            aria-expanded={!isLeftSidebarCollapsed}
            className="toolbar__button"
            onClick={() => setIsLeftSidebarCollapsed((value) => !value)}
            type="button"
          >
            {isLeftSidebarCollapsed ? `Show ${leftSidebarName}` : `Hide ${leftSidebarName}`}
          </button>
          <button
            aria-controls="right-sidebar"
            aria-expanded={!isRightSidebarCollapsed}
            className="toolbar__button"
            onClick={() => setIsRightSidebarCollapsed((value) => !value)}
            type="button"
          >
            {isRightSidebarCollapsed ? `Show ${rightSidebarName}` : `Hide ${rightSidebarName}`}
          </button>
        </div>
      </header>
      <div className="app-shell__body">
        <aside
          className={`app-shell__sidebar${isLeftSidebarCollapsed ? ' app-shell__sidebar--collapsed' : ''}`}
          id="left-sidebar"
        >
          {leftSidebar}
        </aside>
        <main className="app-shell__main">{chart}</main>
        <aside
          className={`app-shell__sidebar${isRightSidebarCollapsed ? ' app-shell__sidebar--collapsed' : ''}`}
          id="right-sidebar"
        >
          {rightSidebar}
        </aside>
      </div>
      <footer className="app-shell__footer">{footer}</footer>
    </div>
  );
}
