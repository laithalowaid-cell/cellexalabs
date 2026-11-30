import type { Metadata } from "next";
import Testimonials from "@/components/Testimonials";

export const metadata: Metadata = {
  title: "Customer Reviews",
  description: "Read reviews from Cellexa Labs clients across the UAE, or leave your own.",
};

// Re-check approved reviews at most once an hour; approving a review refreshes this page at once.
export const revalidate = 3600;

export default function ReviewsPage() {
  return <Testimonials fullPage />;
}
