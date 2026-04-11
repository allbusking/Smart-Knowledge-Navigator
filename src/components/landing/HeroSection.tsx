import { motion } from "framer-motion";
import { ArrowRight, Upload, Sparkles } from "lucide-react";
import { useNavigate } from "react-router-dom";

const HeroSection = () => {
  const navigate = useNavigate();

  return (
    <section className="relative min-h-screen flex items-center justify-center overflow-hidden">
      {/* Background effects */}
      <div className="absolute inset-0 grid-pattern opacity-30" />
      <div className="absolute top-1/4 left-1/4 w-96 h-96 rounded-full gradient-hero blur-3xl animate-pulse-glow" />
      <div className="absolute bottom-1/4 right-1/4 w-72 h-72 rounded-full bg-accent/5 blur-3xl animate-pulse-glow" style={{ animationDelay: "1.5s" }} />

      <div className="relative z-10 max-w-5xl mx-auto px-6 text-center">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full glass mb-8">
            <Sparkles className="w-4 h-4 text-primary" />
            <span className="text-sm text-muted-foreground">Multi-Agent AI Knowledge System</span>
          </div>

          {/* Headline */}
          <h1 className="font-heading text-5xl md:text-7xl lg:text-8xl font-bold tracking-tight mb-6">
            <span className="text-foreground">Your Knowledge,</span>
            <br />
            <span className="text-gradient">Instantly Searchable</span>
          </h1>

          {/* Subtext */}
          <p className="text-lg md:text-xl text-muted-foreground max-w-2xl mx-auto mb-10 leading-relaxed">
            Ask anything. Get accurate, cited answers from all your documents.
            Powered by agentic AI that understands, reasons, and learns.
          </p>

          {/* CTAs */}
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => navigate("/chat")}
              className="gradient-primary text-primary-foreground font-heading font-semibold px-8 py-4 rounded-xl text-lg flex items-center gap-2 glow-primary transition-all"
            >
              Get Started
              <ArrowRight className="w-5 h-5" />
            </motion.button>
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={() => navigate("/upload")}
              className="glass font-heading font-medium px-8 py-4 rounded-xl text-lg flex items-center gap-2 text-foreground hover:bg-secondary/50 transition-all"
            >
              <Upload className="w-5 h-5" />
              Upload Documents
            </motion.button>
          </div>
        </motion.div>

        {/* Chat Preview */}
        <motion.div
          initial={{ opacity: 0, y: 50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          className="mt-20 glass-strong rounded-2xl p-6 max-w-3xl mx-auto text-left"
        >
          <div className="flex items-center gap-2 mb-4">
            <div className="w-3 h-3 rounded-full bg-destructive/60" />
            <div className="w-3 h-3 rounded-full bg-warning/60" />
            <div className="w-3 h-3 rounded-full bg-success/60" />
            <span className="ml-2 text-xs text-muted-foreground font-mono">knowledge-os</span>
          </div>
          <div className="space-y-4">
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-lg bg-secondary flex items-center justify-center text-xs font-mono text-muted-foreground shrink-0">U</div>
              <div className="bg-secondary rounded-xl px-4 py-3 text-sm text-foreground">
                Compare the refund policy across all uploaded vendor contracts
              </div>
            </div>
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-lg gradient-primary flex items-center justify-center text-xs font-mono text-primary-foreground shrink-0">K</div>
              <div className="bg-muted rounded-xl px-4 py-3 text-sm space-y-2">
                <p className="text-foreground">Based on analysis of <span className="text-primary font-medium">3 documents</span>, here are the key differences:</p>
                <div className="flex gap-2 mt-2">
                  <span className="text-xs px-2 py-0.5 rounded bg-primary/10 text-primary">vendor-a.pdf p.12</span>
                  <span className="text-xs px-2 py-0.5 rounded bg-accent/10 text-accent">vendor-b.pdf p.8</span>
                  <span className="text-xs px-2 py-0.5 rounded bg-info/10 text-info">95% confidence</span>
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
};

export default HeroSection;
