"use client";

import { useRef, useState, type ReactNode } from "react";
import { DemoReview } from "./demo-review";
import styles from "./page.module.css";

export function ReviewPreview({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const trigger = useRef<HTMLButtonElement>(null);

  function closeReview() {
    setOpen(false);
    trigger.current?.focus();
  }

  return (
    <div
      className={styles.preview}
      onKeyDown={(event) => {
        if (open && event.key === "Escape") closeReview();
      }}
    >
      {/* Keeping the input mounted preserves its value without reading the URL. */}
      <div hidden={open} className={styles.hero}>
        {children}
      </div>
      <div id="demo-review" hidden={!open} className={styles.report}>
        {open && <DemoReview onClose={closeReview} />}
      </div>
      <div className={styles.actions}>
        <section>
          <h2 className="mb-[7px] uppercase">How it works</h2>
          <ol className="grid gap-1 text-[clamp(12px,1.23cqw,15px)] max-[626px]:text-sm">
            {["Paste a PR link", "Inspect changed lines", "See suggested fixes"].map(
              (step, index) => (
                <li key={step} className="flex items-center gap-3">
                  <span aria-hidden="true" className="text-[11px] text-neutral-400 tabular-nums">
                    0{index + 1}
                  </span>
                  {step}
                </li>
              ),
            )}
          </ol>
        </section>
        <div className="text-right max-[626px]:order-first max-[626px]:text-center">
          <button
            ref={trigger}
            type="button"
            aria-controls="demo-review"
            aria-expanded={open}
            onClick={open ? closeReview : () => setOpen(true)}
            className="inline-flex min-h-11 cursor-pointer items-center gap-[0.36em] text-[clamp(25px,3.85cqw,46px)] leading-[1.12] tracking-[-0.045em] decoration-1 underline-offset-[0.14em] hover:underline focus-visible:outline-2 focus-visible:outline-offset-4 max-[626px]:text-[34px]"
          >
            {open ? "Back to home" : "Try a Demo"}
            {!open && (
              <svg
                viewBox="0 0 24 24"
                className="w-[0.65em]"
                fill="none"
                stroke="currentColor"
                strokeWidth="1.7"
                aria-hidden="true"
              >
                <path d="M3 21 21 3M4 3h17v17" />
              </svg>
            )}
          </button>
          <p className="mt-[3px] text-neutral-300 uppercase">
            {open ? "Close sample review" : "Explore a sample review"}
          </p>
        </div>
      </div>
    </div>
  );
}
