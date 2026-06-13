import { ConfigProvider, App as AntApp } from 'antd';
import { BrowserRouter, Routes, Route } from 'react-router-dom';

import { AppLayout } from './components/AppLayout';
import { DashboardPage } from './pages/DashboardPage';
import { ZaproslarPage } from './pages/ZaproslarPage';
import { MashinalarPage } from './pages/MashinalarPage';
import { TakliflarPage } from './pages/TakliflarPage';

function App() {
  return (
    <ConfigProvider
      theme={{
        token: {
          colorPrimary: '#1677ff',
          borderRadius: 8,
        },
      }}
    >
      <AntApp>
        <BrowserRouter>
          <AppLayout>
            <Routes>
              <Route path="/" element={<DashboardPage />} />
              <Route path="/zaproslar" element={<ZaproslarPage />} />
              <Route path="/mashinalar" element={<MashinalarPage />} />
              <Route path="/takliflar" element={<TakliflarPage />} />
            </Routes>
          </AppLayout>
        </BrowserRouter>
      </AntApp>
    </ConfigProvider>
  );
}

export default App;
