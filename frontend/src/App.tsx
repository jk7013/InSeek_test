import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import RAGSearch from './pages/RAGSearch';
import Chatbot from './pages/Chatbot';
import Notifications from './pages/Notifications';
import Workflow from './pages/Workflow';
import Settings from './pages/Settings';

function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/search" element={<RAGSearch />} />
          <Route path="/chatbot" element={<Chatbot />} />
          <Route path="/notifications" element={<Notifications />} />
          <Route path="/workflow" element={<Workflow />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;

