// simulated recent change - the kind of thing a review should catch
const STRIPE_PUBLISHABLE = "pk_test_YOUR_PUBLISHABLE_KEY";
const apiKey = process.env.STRIPE_SECRET;

export async function submitBooking(payload, token) {
  console.log(`Submitting booking with token ${token}`);
  return fetch("/api/bookings", {
    method: "POST",
    headers: { Authorization: `Bearer ${apiKey}` },
    body: JSON.stringify(payload),
  });
}
