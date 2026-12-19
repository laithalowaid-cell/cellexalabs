"use client";

import { useState } from "react";
import { EMIRATES } from "@/lib/checkout";
import { WHATSAPP_NUMBER } from "@/lib/constants";
import { WhatsAppIcon } from "./icons";

const FREQUENCIES = ["One-off order", "Every month", "Every few months", "Not sure yet"] as const;

interface Enquiry {
  name: string;
  organisation: string;
  emirate: string;
  items: string;
  frequency: string;
  notes: string;
  agreed: boolean;
}

const EMPTY: Enquiry = {
  name: "",
  organisation: "",
  emirate: "",
  items: "",
  frequency: "",
  notes: "",
  agreed: false,
};

type Errors = Partial<Record<keyof Enquiry, string>>;

function validate(e: Enquiry): Errors {
  const errors: Errors = {};
  if (!e.name.trim()) errors.name = "Please enter your name.";
  if (!e.emirate) errors.emirate = "Please choose an emirate.";
  if (!e.items.trim()) errors.items = "Tell us which pens and how many of each.";
  if (!e.agreed) errors.agreed = "Please confirm to continue.";
  return errors;
}

function buildMessage(e: Enquiry) {
  return [
    "Hi Cellexa Labs, I'd like a bulk order quote.",
    "",
    `Name: ${e.name.trim()}`,
    e.organisation.trim() ? `Lab / company: ${e.organisation.trim()}` : null,
    `Emirate: ${e.emirate}`,
    e.frequency ? `How often: ${e.frequency}` : null,
    "",
    "Pens and quantities:",
    e.items.trim(),
    e.notes.trim() ? `\nNotes: ${e.notes.trim()}` : null,
  ]
    .filter((l) => l !== null)
    .join("\n");
}

export default function BulkEnquiryForm() {
  const [form, setForm] = useState<Enquiry>(EMPTY);
  const [errors, setErrors] = useState<Errors>({});
  const set = (patch: Partial<Enquiry>) => {
    setForm((f) => ({ ...f, ...patch }));
    setErrors((er) => {
      const next = { ...er };
      for (const k of Object.keys(patch) as (keyof Enquiry)[]) delete next[k];
      return next;
    });
  };
  const err = (msg?: string) =>
    msg ? <p className="mt-1.5 text-xs text-red-600">{msg}</p> : null;

  function submit(ev: React.FormEvent) {
    ev.preventDefault();
    const found = validate(form);
    setErrors(found);
    if (Object.keys(found).length) return;
    const url = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(buildMessage(form))}`;
    window.open(url, "_blank", "noopener,noreferrer");
  }

  return (
    <form onSubmit={submit} noValidate className="space-y-5">
      <div className="grid gap-5 sm:grid-cols-2">
        <div>
          <label htmlFor="bk-name" className="mb-1.5 block text-xs font-medium text-ink-soft">
            Your name
          </label>
          <input
            id="bk-name"
            type="text"
            autoComplete="name"
            value={form.name}
            onChange={(e) => set({ name: e.target.value })}
            aria-invalid={Boolean(errors.name)}
            className="input"
          />
          {err(errors.name)}
        </div>
        <div>
          <label htmlFor="bk-org" className="mb-1.5 block text-xs font-medium text-ink-soft">
            Lab or company <span className="font-normal">(optional)</span>
          </label>
          <input
            id="bk-org"
            type="text"
            autoComplete="organization"
            value={form.organisation}
            onChange={(e) => set({ organisation: e.target.value })}
            className="input"
          />
        </div>
      </div>

      <div className="grid gap-5 sm:grid-cols-2">
        <div>
          <label htmlFor="bk-emirate" className="mb-1.5 block text-xs font-medium text-ink-soft">
            Emirate
          </label>
          <select
            id="bk-emirate"
            value={form.emirate}
            onChange={(e) => set({ emirate: e.target.value })}
            aria-invalid={Boolean(errors.emirate)}
            className="input"
          >
            <option value="">Select an emirate…</option>
            {EMIRATES.map((em) => (
              <option key={em} value={em}>
                {em}
              </option>
            ))}
          </select>
          {err(errors.emirate)}
        </div>
        <div>
          <label htmlFor="bk-freq" className="mb-1.5 block text-xs font-medium text-ink-soft">
            How often <span className="font-normal">(optional)</span>
          </label>
          <select
            id="bk-freq"
            value={form.frequency}
            onChange={(e) => set({ frequency: e.target.value })}
            className="input"
          >
            <option value="">Choose…</option>
            {FREQUENCIES.map((f) => (
              <option key={f} value={f}>
                {f}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div>
        <label htmlFor="bk-items" className="mb-1.5 block text-xs font-medium text-ink-soft">
          Pens and quantities
        </label>
        <textarea
          id="bk-items"
          rows={4}
          value={form.items}
          onChange={(e) => set({ items: e.target.value })}
          aria-invalid={Boolean(errors.items)}
          className="input resize-none"
          placeholder={"e.g. Retatrutide 20mg × 6\nGHK-Cu 100mg × 4"}
        />
        {err(errors.items)}
      </div>

      <div>
        <label htmlFor="bk-notes" className="mb-1.5 block text-xs font-medium text-ink-soft">
          Anything else <span className="font-normal">(optional)</span>
        </label>
        <textarea
          id="bk-notes"
          rows={2}
          value={form.notes}
          onChange={(e) => set({ notes: e.target.value })}
          className="input resize-none"
          placeholder="Delivery date, payment method, questions"
        />
      </div>

      <div>
        <label
          className={`flex cursor-pointer items-start gap-3 rounded-card border p-3.5 text-[0.8rem] leading-relaxed text-ink transition-colors ${
            errors.agreed ? "border-red-600" : form.agreed ? "border-rosegold bg-blush" : "border-line"
          }`}
        >
          <input
            type="checkbox"
            checked={form.agreed}
            onChange={(e) => set({ agreed: e.target.checked })}
            aria-invalid={Boolean(errors.agreed)}
            className="mt-0.5 h-4 w-4 shrink-0 accent-[var(--color-plum)]"
          />
          <span>
            I have read the{" "}
            <a href="/terms" target="_blank" rel="noopener" className="underline underline-offset-2">
              Terms of Sale
            </a>{" "}
            and{" "}
            <a href="/compliance" target="_blank" rel="noopener" className="underline underline-offset-2">
              Research Use Only policy
            </a>
            . I confirm I am 21 or older and that these products are for laboratory research use
            only, not for human or animal consumption.
          </span>
        </label>
        {err(errors.agreed)}
      </div>

      <button type="submit" className="btn-primary w-full justify-center">
        <WhatsAppIcon width={18} height={18} />
        Send enquiry on WhatsApp
      </button>

      <p className="text-[0.7rem] leading-relaxed text-ink-soft">
        Your details go into the WhatsApp message you send us. They are not stored on this website.
      </p>
    </form>
  );
}
