import { screen } from '@testing-library/react';

import { App } from '@/app/App';
import { renderWithProviders } from '@/lib/utils/test-utils';

describe('App scaffold', () => {
  it('renders the scaffolded trading workspace', () => {
    renderWithProviders(<App />);

    expect(screen.getByRole('heading', { name: 'Trading Terminal' })).toBeInTheDocument();
    expect(screen.getByRole('searchbox', { name: 'Search symbol' })).toBeInTheDocument();
    expect(screen.getByLabelText('Chart workspace')).toBeInTheDocument();
  });
});
