export default function EmptyState({ icon = '📭', message }) {
  return (
    <div className="flex flex-col items-center justify-center py-20 gap-3 text-gray-600">
      <span className="text-5xl">{icon}</span>
      <p className="text-sm">{message}</p>
    </div>
  )
}
