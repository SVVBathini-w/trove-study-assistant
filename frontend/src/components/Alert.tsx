type AlertProps = {
  message: string;
  onDismiss: () => void;
};

export function Alert({ message, onDismiss }: AlertProps) {
  return (
    <div className="flex items-start justify-between gap-4 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
      <p>{message}</p>
      <button
        type="button"
        onClick={onDismiss}
        className="rounded-md px-2 py-1 font-medium text-red-700 hover:bg-red-100"
      >
        Dismiss
      </button>
    </div>
  );
}
