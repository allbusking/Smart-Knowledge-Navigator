import HeroSection from "@/components/landing/HeroSection";
import FeaturesSection from "@/components/landing/FeaturesSection";
import AgentPipeline from "@/components/landing/AgentPipeline";
import ComparisonSection from "@/components/landing/ComparisonSection";
import FooterSection from "@/components/landing/FooterSection";

const Index = () => (
  <div className="min-h-screen bg-background">
    <HeroSection />
    <FeaturesSection />
    <AgentPipeline />
    <ComparisonSection />
    <FooterSection />
  </div>
);

export default Index;
