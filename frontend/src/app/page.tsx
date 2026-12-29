import Image from "next/image";
import { ReviewPreview } from "./review-preview";
import styles from "./page.module.css";

export default function Home() {
  return (
    <main className={styles.page}>
      <header className={styles.header}>
        <div className="flex items-center gap-[7px] font-medium tracking-tight">
          <svg
            aria-hidden="true"
            viewBox="0 0 26 26"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            className="w-[clamp(19px,2.3cqw,26px)]"
          >
            <circle cx="5" cy="5" r="3" />
            <circle cx="5" cy="21" r="3" />
            <circle cx="21" cy="21" r="3" />
            <path d="M5 8v10m16 0v-7a6 6 0 0 0-6-6h-3m4-4-4 4 4 4" />
          </svg>
          ReviewPilot
        </div>
        <p className="text-center max-[626px]:col-span-full max-[626px]:row-start-2">
          AI code review for public<br />GitHub pull requests
        </p>
        <p className="text-right">
          Read only<br />No sign-in required
        </p>
      </header>

      <ReviewPreview>
        <h1 className={styles.wordmark} aria-label="ReviewPilot">
          <span className="font-serif">R</span>eview<span className="font-serif">P</span>ilo<span className="font-serif">t</span>
        </h1>
        <div className={styles.prompt}>
          <input
            type="url"
            aria-label="Public GitHub pull request URL"
            aria-describedby="availability"
            placeholder="Paste PR URL"
            spellCheck={false}
            autoCapitalize="off"
            autoComplete="off"
          />
          <div className="justify-self-end text-center leading-[1.15] text-neutral-400">
            <button
              type="button"
              disabled
              aria-describedby="availability"
              className="block cursor-not-allowed text-[clamp(12px,1.1cqw,14px)] tracking-tight"
            >
              Analyze PR
            </button>
            <p id="availability" className="mt-[3px] text-[clamp(11px,1.15cqw,13px)]">
              Coming soon
            </p>
          </div>
        </div>
        <div className={styles.portrait}>
          <Image
            src="/pointing.png"
            width={1152}
            height={2048}
            alt=""
            loading="eager"
            unoptimized
          />
        </div>
      </ReviewPreview>
    </main>
  );
}
