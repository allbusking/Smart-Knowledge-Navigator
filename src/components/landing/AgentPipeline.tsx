import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";
import { useNavigate } from "react-router-dom";

const AgentPipeline = () => {
  const navigate = useNavigate();

  const agents = [
    { name: "Planning", emoji: "🧠", desc: "Intent & strategy" },
    { name: "Decomposition", emoji: "🔀", desc: "Sub-queries" },
    { name: "Retrieval", emoji: "🔍", desc: "Hybrid search" },
    { name: "Re-Ranker", emoji: "📊", desc: "Feedback-driven" },
    { name: "Synthesis", emoji: "✍️", desc: "Multi-hop answer" },
    { name: "Validation", emoji: "✅", desc: "Confidence check" },
  ];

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
            Agent <span className="text-gradient">Pipeline</span>
          </h2>
          <p className="text-muted-foreground text-lg">Every query flows through 6 specialized agents.</p>
        </motion.div>

        <div className="flex flex-wrap items-center justify-center gap-3">
          {agents.map((agent, i) => (
            <motion.div
              key={agent.name}
              initial={{ opacity: 0, scale: 0.9 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.1 }}
              className="flex items-center gap-3"
            >
              <div className="glass rounded-xl p-4 text-center min-w-[120px] hover:bg-secondary/30 transition-colors">
                <div className="text-2xl mb-1">{agent.emoji}</div>
                <div className="font-heading font-semibold text-sm text-foreground">{agent.name}</div>
                <div className="text-xs text-muted-foreground">{agent.desc}</div>
              </div>
              {i < agents.length - 1 && (
                <ArrowRight className="w-4 h-4 text-primary hidden md:block" />
              )}
            </motion.div>
          ))}
        </div>

        <motion.div
          initial={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
          viewport={{ once: true }}
          className="text-center mt-16"
        >
          <button
            onClick={() => navigate("/chat")}
            className="gradient-primary text-primary-foreground font-heading font-semibold px-8 py-4 rounded-xl text-lg glow-primary"
          >
            Try It Now
          </button>
        </motion.div>
      </div>
    </section>
  );
};

export default AgentPipeline;
