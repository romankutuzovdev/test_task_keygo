import InternalTasksPanel from "@/components/InternalTasksPanel";

export default function BookingPage({
  params,
}: {
  params: { booking_id: string };
}) {
  return <InternalTasksPanel bookingId={params.booking_id} />;
}

