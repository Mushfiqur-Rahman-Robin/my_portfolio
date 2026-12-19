import { lazy, Suspense, useEffect, useRef, useState } from 'react';
import { BrowserRouter as Router, Routes, Route, useLocation } from 'react-router-dom';
import Navbar from './components/Navbar.tsx';
import Footer from './components/Footer.tsx';
import Home from './pages/Home.tsx';
import { trackPageVisit, trackVisitorCount } from './utils/visitor';

const About = lazy(() => import('./pages/About.tsx'));
const Contact = lazy(() => import('./pages/Contact.tsx'));
const ProjectList = lazy(() => import('./components/ProjectList.tsx'));
const ProjectDetail = lazy(() => import('./pages/ProjectDetail.tsx'));
const Resume = lazy(() => import('./pages/Resume.tsx'));
const ExperienceList = lazy(() => import('./pages/ExperienceList.tsx'));
const ExperienceDetail = lazy(() => import('./pages/ExperienceDetail.tsx'));
const CertificationList = lazy(() => import('./pages/CertificationList.tsx'));
const AchievementList = lazy(() => import('./pages/AchievementList.tsx'));
const PublicationList = lazy(() => import('./pages/PublicationList.tsx'));
const ChatbotWidget = lazy(() => import('./components/ChatbotWidget.tsx'));

import './App.css';

const PageLoader = () => (
  // Reserve the full viewport while a lazy route chunk loads and tag it so the
  // footer can be hidden (see index.css): the app shell (flex column,
  // min-height 100vh) would otherwise pin the footer inside the visible area
  // and shift it whenever the route renders — a large CLS on every navigation.
  <div className="loading-message route-loading" style={{ padding: '4rem 1rem', textAlign: 'center', minHeight: '100vh' }}>
    Loading...
  </div>
);

// Mount the chatbot only once the browser is idle. Without this, the widget's
// chunk (and the 42 KiB axios chunk it depends on) is fetched during the
// initial load, competing with the critical path and dragging LCP down.
function DeferredChatbot() {
  const [show, setShow] = useState(false);

  useEffect(() => {
    let cancelled = false;
    const reveal = () => {
      if (!cancelled) setShow(true);
    };

    // requestIdleCallback alone can be starved on a busy main thread, so the
    // timeout option guarantees the widget always appears.
    if (window.requestIdleCallback) {
      const idleId = window.requestIdleCallback(reveal, { timeout: 3000 });
      return () => {
        cancelled = true;
        window.cancelIdleCallback(idleId);
      };
    }

    const timeoutId = window.setTimeout(reveal, 2000);
    return () => {
      cancelled = true;
      window.clearTimeout(timeoutId);
    };
  }, []);

  if (!show) return null;
  return <ChatbotWidget />;
}

function VisitorTracker() {
  const location = useLocation();
  const isFirstRender = useRef(true);

  useEffect(() => {
    // Count a distinct visitor once per browser (backend deduplicates by visitor_id)
    // and log the landing page.
    trackVisitorCount(location.pathname);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    // Skip the landing page here; it was already logged by trackVisitorCount.
    // Log every subsequent route navigation without affecting the visitor count.
    if (isFirstRender.current) {
      isFirstRender.current = false;
      return;
    }
    trackPageVisit(location.pathname);
  }, [location.pathname]);

  return null;
}

function App() {
  return (
    <Router>
      <VisitorTracker />
      <div className="app-container">
        <Navbar />
        <main className="content">
          <Suspense fallback={<PageLoader />}>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/about" element={<About />} />
              <Route path="/projects" element={<ProjectList />} />
              <Route path="/projects/:id" element={<ProjectDetail />} />
              <Route path="/resume" element={<Resume />} />
              <Route path="/experience" element={<ExperienceList />} />
              <Route path="/experience/:id" element={<ExperienceDetail />} />
              <Route path="/certifications" element={<CertificationList />} />
              <Route path="/achievements" element={<AchievementList />} />
              <Route path="/publications" element={<PublicationList />} />
              <Route path="/contact" element={<Contact />} />
            </Routes>
          </Suspense>
        </main>
        <Footer />
      </div>
      <Suspense fallback={null}>
        <DeferredChatbot />
      </Suspense>
    </Router>
  );
}

export default App;
