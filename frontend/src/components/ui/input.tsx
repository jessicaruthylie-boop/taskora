import type { ComponentProps } from "react";
import { cn } from "@/lib/utils";

export function Input({ className, type, ...props }: ComponentProps<"input">) {
  return (
    <input
      type={type}
      data-slot="input"
      className={cn(
        "lit flex w-full min-w-0 rounded-lg disabled:pointer-events-none disabled:opacity-50 aria-invalid:border-red-300",
        className,
      )}
      {...props}
    />
  );
}
