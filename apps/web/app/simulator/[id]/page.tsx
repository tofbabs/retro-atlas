import { SimulatorFlow } from "@/components/simulator-flow";

export default function SimulatorPage({ params }: { params: { id: string } }) {
  return <SimulatorFlow simulatorId={params.id} />;
}
