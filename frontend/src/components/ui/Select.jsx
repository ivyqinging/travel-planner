export default function Select({
  label,
  options = [],
  error,
  className = '',
  id,
  placeholder = '请选择...',
  ...props
}) {
  const selectId = id || label?.toLowerCase().replace(/\s+/g, '-');
  return (
    <div className={`space-y-1.5 ${className}`}>
      {label && (
        <label htmlFor={selectId} className="block text-sm font-medium text-ink-700">
          {label}
        </label>
      )}
      <select id={selectId} className={`select-base ${error ? 'border-red-400' : ''}`} {...props}>
        <option value="">{placeholder}</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
      {error && <p className="text-xs text-red-500">{error}</p>}
    </div>
  );
}
