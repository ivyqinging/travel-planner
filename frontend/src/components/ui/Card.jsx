import { motion } from 'framer-motion';

export default function Card({
  children,
  className = '',
  hover = false,
  padding = true,
  onClick = null,
  ...props
}) {
  const Component = onClick ? motion.button : motion.div;
  return (
    <Component
      whileHover={hover || onClick ? { y: -2 } : undefined}
      className={`${hover ? 'card-hover' : 'card-base'} ${padding ? 'p-6' : ''} ${onClick ? 'cursor-pointer text-left w-full' : ''} ${className}`}
      onClick={onClick}
      {...props}
    >
      {children}
    </Component>
  );
}
