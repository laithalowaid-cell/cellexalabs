import type { Metadata } from "next";
import Link from "next/link";
import { DISCOUNT_TIERS, FREE_DELIVERY_THRESHOLD } from "@/lib/promos";
import BulkEnquiryForm from "@/components/BulkEnquiryForm";
import { ArrowRight } from "@/components/icons";

export const metadata: Metadata = {
  title: "Bulk Orders",
  description:
    "Bulk pricing on Cellexa Labs research peptide pens. Mix any pens, the discount grows with the order, and larger orders get a personal quote on WhatsApp.",
};

// Tiers come straight from the cart rules, so this page and the cart never disagree.
const tiers = [...DISCOUNT_TIERS].sort((a, b) => a.minQty - b.minQty);

function tierRange(i: number) {
  const from = tiers[i].minQty;
  const next = tiers[i + 1]?.minQty;
  if (!next) return `${from}+ pens`;
  if (next - 1 === from) return `${from} pens`;
  return `${from}–${next - 1} pens`;
}

export default function BulkPage() {
  return (
    <div className="mx-auto max-w-5xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="text-center">
        <p className="eyebrow mb-4 text-rosegold-deep">Cellexa Labs · Bulk Orders</p>
        <h1 className="font-display text-4xl font-semibold leading-tight text-plum-deep sm:text-5xl">
          Order more.
          <br />
          Pay less per pen.
        </h1>
        <p className="mx-auto mt-5 max-w-xl text-sm leading-relaxed text-ink-soft sm:text-base">
          Mix any pens from the range. The discount is applied to every item in the order and
          is worked out automatically in the cart.
        </p>
      </div>

      <div className="mt-14 grid grid-cols-2 gap-4 lg:grid-cols-4">
        {tiers.map((t, i) => {
          const best = i === tiers.length - 1;
          return (
            <div
              key={t.minQty}
              className={
                best
                  ? "rounded-card bg-plum-deep p-6 text-white"
                  : "surface-card p-6"
              }
            >
              <div
                className={`text-[0.7rem] uppercase tracking-wide ${best ? "text-white/70" : "text-ink-soft"}`}
              >
                {tierRange(i)}
                {best ? " · best value" : ""}
              </div>
              <div
                className={`mt-2 font-display text-4xl font-semibold ${best ? "text-white" : "text-plum-deep"}`}
              >
                {t.percent}% off
              </div>
            </div>
          );
        })}
      </div>

      <p className="mt-6 text-center text-xs leading-relaxed text-ink-soft">
        Free UAE delivery on 3 or more items, or on any order over{" "}
        {FREE_DELIVERY_THRESHOLD.toLocaleString("en-US")} AED.
      </p>

      <div className="mt-20 grid gap-10 lg:grid-cols-[1fr_1.2fr] lg:gap-14">
        <div>
          <p className="eyebrow text-rosegold-deep">Larger or repeat orders</p>
          <h2 className="mt-2 font-display text-2xl font-medium text-plum-deep sm:text-3xl">
            Ask for a bulk quote
          </h2>
          <p className="mt-4 text-sm leading-relaxed text-ink-soft">
            Ordering for a lab or team, or buying every month? Tell us what you need and we&apos;ll
            reply on WhatsApp with a price, stock and a delivery date.
          </p>
          <p className="mt-4 text-sm leading-relaxed text-ink-soft">
            Smaller order? The discounts above apply on their own when you check out.
          </p>
          <Link href="/shop" className="btn-ghost mt-6 inline-flex">
            Browse the catalog
            <ArrowRight width={16} height={16} />
          </Link>
        </div>

        <div className="surface-card p-6 sm:p-8">
          <BulkEnquiryForm />
        </div>
      </div>
    </div>
  );
}
