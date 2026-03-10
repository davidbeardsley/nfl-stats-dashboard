import type { ReactNode } from 'react';
import { useEffect, useRef, useState } from 'react';

import {
  Panel,
  PanelGroup,
  PanelResizeHandle,
  type ImperativePanelHandle,
} from 'react-resizable-panels';

interface LayoutShellProps {
  chart: ReactNode;
  footer: ReactNode;
  leftSidebar: ReactNode;
  leftSidebarName: string;
  rightSidebar: ReactNode;
  rightSidebarName: string;
  toolbar: ReactNode;
}

interface CollapsedPanelsState {
  left: boolean;
  right: boolean;
}

const collapsedPanelsStorageKey = 'trading-terminal.collapsed-panels';

function readCollapsedPanelsState(): CollapsedPanelsState {
  if (typeof window === 'undefined') {
    return { left: false, right: false };
  }

  const storedValue = window.localStorage.getItem(collapsedPanelsStorageKey);

  if (!storedValue) {
    return { left: false, right: false };
  }

  try {
    return JSON.parse(storedValue) as CollapsedPanelsState;
  } catch {
    return { left: false, right: false };
  }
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
  const [collapsedPanels, setCollapsedPanels] = useState<CollapsedPanelsState>(() =>
    readCollapsedPanelsState(),
  );
  const leftPanelRef = useRef<ImperativePanelHandle | null>(null);
  const rightPanelRef = useRef<ImperativePanelHandle | null>(null);

  useEffect(() => {
    window.localStorage.setItem(collapsedPanelsStorageKey, JSON.stringify(collapsedPanels));
  }, [collapsedPanels]);

  useEffect(() => {
    if (collapsedPanels.left) {
      leftPanelRef.current?.collapse();
    } else {
      leftPanelRef.current?.expand();
    }
  }, [collapsedPanels.left]);

  useEffect(() => {
    if (collapsedPanels.right) {
      rightPanelRef.current?.collapse();
    } else {
      rightPanelRef.current?.expand();
    }
  }, [collapsedPanels.right]);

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
            aria-expanded={!collapsedPanels.left}
            className="toolbar__button"
            onClick={() =>
              setCollapsedPanels((value) => ({ ...value, left: !value.left }))
            }
            type="button"
          >
            {collapsedPanels.left ? `Show ${leftSidebarName}` : `Hide ${leftSidebarName}`}
          </button>
          <button
            aria-controls="right-sidebar"
            aria-expanded={!collapsedPanels.right}
            className="toolbar__button"
            onClick={() =>
              setCollapsedPanels((value) => ({ ...value, right: !value.right }))
            }
            type="button"
          >
            {collapsedPanels.right ? `Show ${rightSidebarName}` : `Hide ${rightSidebarName}`}
          </button>
        </div>
      </header>
      <PanelGroup
        autoSaveId="trading-terminal.layout"
        className="app-shell__body"
        direction="horizontal"
      >
        <Panel
          collapsedSize={0}
          collapsible
          defaultSize={20}
          id="left-sidebar"
          minSize={16}
          order={1}
          ref={leftPanelRef}
        >
          <aside
            className="app-shell__sidebar"
            id="left-sidebar-panel"
          >
            {!collapsedPanels.left ? leftSidebar : null}
          </aside>
        </Panel>
        <PanelResizeHandle className="app-shell__resize-handle" />
        <Panel
          defaultSize={55}
          id="main-panel"
          minSize={30}
          order={2}
        >
          <main className="app-shell__main">{chart}</main>
        </Panel>
        <PanelResizeHandle className="app-shell__resize-handle" />
        <Panel
          collapsedSize={0}
          collapsible
          defaultSize={25}
          id="right-sidebar"
          minSize={18}
          order={3}
          ref={rightPanelRef}
        >
          <aside
            className="app-shell__sidebar"
            id="right-sidebar-panel"
          >
            {!collapsedPanels.right ? rightSidebar : null}
          </aside>
        </Panel>
      </PanelGroup>
      <footer className="app-shell__footer">{footer}</footer>
    </div>
  );
}
