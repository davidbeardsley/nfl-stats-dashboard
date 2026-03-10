import { screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

import { App } from '@/app/App';
import { renderWithProviders } from '@/lib/utils/test-utils';

describe('App scaffold', () => {
  it('renders the scaffolded trading workspace', () => {
    renderWithProviders(<App />);

    expect(screen.getByRole('heading', { name: 'Trading Terminal' })).toBeInTheDocument();
    expect(screen.getByRole('searchbox', { name: 'Search symbol' })).toBeInTheDocument();
    expect(screen.getByLabelText('Chart workspace')).toBeInTheDocument();
  });

  it('toggles the watchlist panel from the workspace toolbar', async () => {
    const user = userEvent.setup();

    renderWithProviders(<App />);

    await user.click(screen.getByRole('button', { name: 'Hide Watchlist' }));

    expect(screen.queryByLabelText('Watchlist')).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Show Watchlist' })).toBeInTheDocument();
  });

  it('switches the active chart interval from the toolbar', async () => {
    const user = userEvent.setup();

    renderWithProviders(<App />);

    await user.click(screen.getByRole('button', { name: '1h' }));

    expect(screen.getByText('1h seeded OHLCV')).toBeInTheDocument();
  });

  it('switches the chart presentation mode', async () => {
    const user = userEvent.setup();

    renderWithProviders(<App />);

    await user.click(screen.getByRole('button', { name: 'line' }));

    expect(screen.getByRole('button', { name: 'line' })).toHaveAttribute('aria-pressed', 'true');
  });
});
