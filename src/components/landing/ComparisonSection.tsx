import { motion } from "framer-motion";
import { Check, X } from "lucide-react";

const comparisons = [
  { feature: "Source citations with page numbers", us: true, them: false },
  { feature: "Multi-agent pipeline", us: true, them: false },
  { feature: "Contradiction detection", us: true, them: false },
  { feature: "Self-learning from feedback", us: true, them: false },
  { feature: "Your own documents", us: true, them: false },
  { feature: "Confidence scoring", us: true, them: false },
  { feature: "Knowledge gap detection", us: true, them: false },
  { feature: "Explainable retrieval", us: true, them: false },
];

const ComparisonSection = () => {
  return (
    <section className="py-32 relative">
      <div className="max-w-4xl mx-auto px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="font-heading text-4xl md:text-5xl font-bold mb-4">
            Beyond <span className="text-gradient-accent">Generic AI</span>
          </h2>
          <p className="text-muted-foreground text-lg">Purpose-built for organizational knowledge.</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="glass-strong rounded-2xl overflow-hidden"
        >
          <div className="grid grid-cols-3 p-4 border-b border-border">
            <div className="text-sm text-muted-foreground font-medium">Feature</div>
            <div className="text-center font-heading font-semibold text-primary">Knowledge OS</div>
            <div className="text-center font-heading font-semibold text-muted-foreground">Generic LLMs</div>
          </div>
          {comparisons.map((row, i) => (
            <div key={row.feature} className={`grid grid-cols-3 p-4 ${i < comparisons.length - 1 ? "border-b border-border/50" : ""}`}>
              <div className="text-sm text-foreground">{row.feature}</div>
              <div className="text-center">
                <Check className="w-5 h-5 text-primary mx-auto" />
              </div>
              <div className="text-center">
                <X className="w-5 h-5 text-muted-foreground/40 mx-auto" />
              </div>
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  );
};

export default ComparisonSection;
