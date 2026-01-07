import { Routes, Route, Navigate } from "react-router-dom";
import { UserProvider } from "./contexts/UserContext";
import ButtonGradient from "./assets/svg/ButtonGradient";
import Benefits from "./components/Benefits";
import Collaboration from "./components/Collaboration";
import Footer from "./components/Footer";
import Header from "./components/Header";
import Hero from "./components/Hero";
import Pricing from "./components/Pricing";
import Roadmap from "./components/Roadmap";
import Services from "./components/Services";
import RepositoryScanner from "./pages/RepositoryScanner";
import DeveloperDashboard from "./pages/developer_dashboard";
import ScanningProgress from "./pages/ScanningProgress";
import AuthCallback from "./pages/authcallback";
import LanguagePage from "./pages/LanguagePage";
import ResumeDemo from "./pages/ResumeDemo";

// Landing Page Component - Clean Brainwave Style
const LandingPage = () => {
  return (
    <div className="pt-[4.75rem] lg:pt-[5.25rem] overflow-hidden">
      <Header />
      <Hero />
      <Benefits />
      <Collaboration />
      <Services />
      <Pricing />
      <Roadmap />
      <Footer />
    </div>
  );
};

const App = () => {
  return (
    <UserProvider>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/resume-demo" element={<ResumeDemo />} />
        <Route path="/scan" element={<RepositoryScanner />} />
        <Route path="/scanning" element={<ScanningProgress />} />
        <Route path="/dashboard/*" element={<DeveloperDashboard />} />
        <Route path="/rankings" element={<Navigate to="/dashboard/ranks" replace />} />
        <Route path="/language" element={<LanguagePage />} />
        <Route path="/auth/callback" element={<AuthCallback />} />
      </Routes>
      <ButtonGradient />
    </UserProvider>
  );
};

export default App;
