import { motion } from "framer-motion";
import { Brain, Quote, AlertTriangle, TrendingUp, Layers, Search, Zap, RefreshCw } from "lucide-react";

const features = [
  {
    icon: Brain,
    title: "Multi-Agent Pipeline",
    description: "Planning, decomposition, retrieval, re-ranking, and synthesis agents work together.",
    color: "text-primary",
  },
  {
    icon: Quote,
    title: "Citation-Based Answers",
    description: "Every response includes source documents, page numbers, and highlighted text.",
    color: "text-info",
  },
  {
    icon: AlertTriangle,
    title: "Contradiction Detection",
    description: "Automatically flags conflicting information across your documents.",
    color: "text-warning",
  },
  {
    icon: TrendingUp,
    title: "Self-Learning System",
    description: "Feedback-driven re-ranking improves retrieval accuracy over time.",
    color: "text-success",
  },
  {
    icon: Layers,
    title: "Multi-Hop Reasoning",
    description: "Combines information from multiple sources for complex queries.",
    color: "text-accent",
  },
  {
    icon: Search,
    title: "Hybrid Search",
    description: "Vector similarity + keyword matching for comprehensive retrieval.",
    color: "text-primary",
  },
  {
    icon: Zap,
    title: "Query Decomposition",
    description: "Breaks complex questions into sub-queries and recombines results.",
    color: "text-warning",
  },
  {
    icon: RefreshCw,
    title: "Self-Healing Retrieval",
    description: "Low confidence triggers automatic re-search with expanded strategies.",
    color: "text-info",
  },
];

const FeaturesSection = () => {
  return (
    <section className="py-32 relative">
      <div className="max-w-6xl mx-auto px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-16"
        >
          <h2 className="font-heading text-4xl md:text-5xl font-bold mb-4">
            <span className="text-gradient">Agentic AI</span> Architecture
          </h2>
          <p className="text-muted-foreground text-lg max-w-xl mx-auto">
            Not just another chatbot — a modular, explainable knowledge system.
          </p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {features.map((feature, i) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.05 }}
              className="glass rounded-xl p-6 hover:bg-secondary/30 transition-colors group"
            >
              <feature.icon className={`w-8 h-8 ${feature.color} mb-4 group-hover:scale-110 transition-transform`} />
              <h3 className="font-heading font-semibold text-foreground mb-2">{feature.title}</h3>
              <p className="text-sm text-muted-foreground leading-relaxed">{feature.description}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};

export default FeaturesSection;
