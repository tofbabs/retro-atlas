import { SimulatorFlow } from "@/components/simulator-flow";

export default async function SimulatorPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <SimulatorFlow simulatorId={id} />;
}
