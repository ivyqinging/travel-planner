import { motion } from 'framer-motion';

export default function PageContainer({ children, className = '' }) {
  return (
    <main className="flex-1">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3, ease: 'easeOut' }}
        className={`max-w-6xl mx-auto px-6 py-8 ${className}`}
      >
        {children}
      </motion.div>
    </main>
  );
}
