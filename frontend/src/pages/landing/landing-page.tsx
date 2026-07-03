import { motion, type Variants } from 'framer-motion';
import { ArrowRight, Lightbulb, Network, TrendingUp } from 'lucide-react';
import { Link } from 'react-router-dom';

import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardTitle } from '@/components/ui/card';

const CAPABILITIES = [
  {
    icon: Network,
    title: 'Why did it happen?',
    description:
      'Move beyond dashboards. Causal inference isolates the true drivers behind outcomes, not just correlations.',
  },
  {
    icon: TrendingUp,
    title: 'What happens if we change?',
    description:
      'Counterfactual simulation quantifies the effect of interventions before you commit resources.',
  },
  {
    icon: Lightbulb,
    title: 'What should we do?',
    description:
      'Decision science turns estimates into ranked, defensible recommendations with transparent assumptions.',
  },
] as const;

const fadeUp: Variants = {
  hidden: { opacity: 0, y: 12 },
  visible: (i: number) => ({
    opacity: 1,
    y: 0,
    transition: { delay: 0.06 * i, duration: 0.4, ease: 'easeOut' },
  }),
};

export function LandingPage() {
  return (
    <div className="mx-auto w-full max-w-6xl px-6">
      <section className="flex flex-col items-center py-24 text-center">
        <motion.div
          initial="hidden"
          animate="visible"
          custom={0}
          variants={fadeUp}
          className="border-border/60 bg-muted/40 text-muted-foreground mb-6 inline-flex items-center gap-2 rounded-full border px-3 py-1 text-xs font-medium"
        >
          <span className="size-1.5 rounded-full bg-emerald-500" />
          Decision Intelligence, not just BI
        </motion.div>

        <motion.h1
          initial="hidden"
          animate="visible"
          custom={1}
          variants={fadeUp}
          className="max-w-3xl text-4xl font-semibold tracking-tight text-balance sm:text-5xl"
        >
          Understand <span className="text-muted-foreground">why</span> it happened — and decide
          what to do next.
        </motion.h1>

        <motion.p
          initial="hidden"
          animate="visible"
          custom={2}
          variants={fadeUp}
          className="text-muted-foreground mt-5 max-w-2xl text-lg text-balance"
        >
          Delphi combines statistics, causal inference, and decision science to explain outcomes and
          recommend actions. Rigorous and transparent by design — language models only explain the
          math, they never replace it.
        </motion.p>

        <motion.div
          initial="hidden"
          animate="visible"
          custom={3}
          variants={fadeUp}
          className="mt-8 flex flex-wrap items-center justify-center gap-3"
        >
          <Button asChild size="lg">
            <Link to="/app">
              Open the platform
              <ArrowRight className="size-4" />
            </Link>
          </Button>
          <Button asChild size="lg" variant="outline">
            <a href="https://github.com" target="_blank" rel="noreferrer">
              Documentation
            </a>
          </Button>
        </motion.div>
      </section>

      <section className="grid gap-4 pb-24 md:grid-cols-3">
        {CAPABILITIES.map((capability, index) => {
          const Icon = capability.icon;
          return (
            <motion.div
              key={capability.title}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true, margin: '-80px' }}
              custom={index}
              variants={fadeUp}
            >
              <Card className="h-full">
                <CardContent className="flex flex-col gap-3">
                  <div className="bg-muted text-foreground flex size-9 items-center justify-center rounded-md">
                    <Icon className="size-4" />
                  </div>
                  <CardTitle className="text-base">{capability.title}</CardTitle>
                  <CardDescription>{capability.description}</CardDescription>
                </CardContent>
              </Card>
            </motion.div>
          );
        })}
      </section>
    </div>
  );
}
