import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getPatient } from "../../api/patientApi.js";
import { ExportButton } from "../../components/common/ExportButton.jsx";
import { formatDate } from "../../utils/formatters.js";

export default function PatientDetailPage() {
  const { id } = useParams();
  const [patient, setPatient] = useState(null);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const data = await getPatient(id);
        if (!cancelled) setPatient(data);
      } catch {
        if (!cancelled) setPatient(null);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [id]);

  if (!patient) {
    return <p className="text-sm text-slate-600">Loading…</p>;
  }

  const exportColumns = [
    { label: "Field", accessor: "field" },
    { label: "Value", accessor: "value" },
  ];
  const exportRows = [
    { field: "MRN", value: patient.medical_record_number },
    { field: "Name", value: `${patient.first_name} ${patient.last_name}` },
    { field: "DOB", value: patient.date_of_birth },
  ];

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-slate-900">
          {patient.first_name} {patient.last_name}
        </h1>
        <ExportButton rows={exportRows} columns={exportColumns} filenameStem={`patient-${patient.id}`} />
      </div>
      <dl className="grid gap-3 rounded-lg border border-slate-200 bg-white p-4 text-sm sm:grid-cols-2">
        <div>
          <dt className="text-slate-500">MRN</dt>
          <dd className="font-medium">{patient.medical_record_number}</dd>
        </div>
        <div>
          <dt className="text-slate-500">DOB</dt>
          <dd className="font-medium">{patient.date_of_birth}</dd>
        </div>
        <div>
          <dt className="text-slate-500">Updated</dt>
          <dd className="font-medium">{formatDate(patient.updated_at)}</dd>
        </div>
      </dl>
    </div>
  );
}
