import { useEffect, useRef, useState } from "react";

const diff = [
  { line: 11, code: "function addToCart(item, qty) {" },
  { line: 12, code: "−   if (qty > 0) {", change: "removed" },
  { line: 12, code: "+   if (qty >= 0) {", change: "added" },
  { line: 13, code: "    cart.add(item, qty)" },
  { line: 14, code: "  }" },
  { line: 15, code: "}" },
];

export function DemoReview({ onClose }: { onClose: () => void }) {
  const closeButton = useRef<HTMLButtonElement>(null);
  const [showFix, setShowFix] = useState(false);

  useEffect(() => {
    closeButton.current?.focus();
  }, []);

  return (
    <article
      aria-labelledby="sample-pr"
      className="mx-auto w-full max-w-[830px] border-y border-[#555] bg-[#090909] text-left leading-[1.25] text-white"
    >
      <div className="flex items-center justify-between border-b border-[#303030] px-[2.4cqw] py-1 text-[clamp(11px,1.15cqw,14px)] uppercase">
        <h2 id="sample-pr">
          <span className="bg-white px-1.5 py-0.5 font-medium text-black">
            Mock review
          </span>{" "}
          &nbsp; / &nbsp; PR #42
        </h2>
        <button
          ref={closeButton}
          type="button"
          onClick={onClose}
          className="flex min-h-11 cursor-pointer items-center gap-2 uppercase focus-visible:outline-2 focus-visible:outline-offset-4 min-[626px]:min-h-10"
        >
          Close
          <span aria-hidden="true" className="font-[Arial] text-[22px] leading-none">
            ×
          </span>
        </button>
      </div>
      <div className="grid items-center min-[626px]:grid-cols-[1.08fr_1fr]">
        <div className="min-w-0 py-[18px] font-[Consolas,monospace] text-[clamp(12px,1.4cqw,15px)] leading-[1.7]">
          <div className="mb-2.5 px-2.5 py-px text-[#eee] min-[626px]:px-[1.8cqw]">
            src/cart.ts
          </div>
          {diff.map(({ line, code, change }) => (
            <div
              key={`${line}-${change}`}
              data-change={change}
              className="flex gap-2.5 px-2.5 py-px data-[change=removed]:bg-[#2a1717] data-[change=removed]:text-[#ffb9b9] data-[change=added]:bg-[#102a1e] data-[change=added]:text-[#bbf2d3] min-[626px]:px-[1.8cqw]"
            >
              <span className="text-[#a9a9a9]">{line}</span>
              <code className="wrap-anywhere whitespace-pre-wrap [font:inherit]">
                {code}
              </code>
            </div>
          ))}
        </div>
        <div className="border-t border-[#333] p-4 min-[626px]:border-t-0 min-[626px]:border-l min-[626px]:px-[3cqw] min-[626px]:py-5">
          <span className="text-[clamp(11px,1.15cqw,14px)] text-[#fcda9a] uppercase">
            Medium &nbsp; / &nbsp; Line 12
          </span>
          <h3 className="my-[9px] text-[clamp(24px,3.4cqw,37px)] leading-[1.08] tracking-[-0.045em]">
            The cart now accepts zero.
          </h3>
          <p className="text-[clamp(14px,1.5cqw,17px)] leading-[1.4] text-[#ccc]">
            With a quantity of 0, the new check still calls cart.add. Require a
            positive quantity first.
          </p>
          <button
            type="button"
            aria-expanded={showFix}
            aria-controls="demo-correction"
            onClick={() => setShowFix((shown) => !shown)}
            className="mt-[13px] flex min-h-11 w-full cursor-pointer items-center justify-between border-t border-[#444] text-[14px] focus-visible:outline-2 focus-visible:outline-offset-4 min-[626px]:min-h-10"
          >
            {showFix ? "Hide suggested fix" : "Show suggested fix"}
            <span aria-hidden="true" className="text-[19px]">
              {showFix ? "−" : "+"}
            </span>
          </button>
          <code
            id="demo-correction"
            hidden={!showFix}
            className="block font-[Consolas,monospace] text-[14px] leading-normal text-[#bbf2d3]"
          >
            {"if (qty > 0) {"}
          </code>
        </div>
      </div>
    </article>
  );
}
