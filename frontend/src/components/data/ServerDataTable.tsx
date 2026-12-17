import { useState } from "react";
import { DataGrid, GridColDef } from "@mui/x-data-grid";
import { IconButton, Tooltip } from "@mui/material";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import CorregirCierreDialog from "@/features/tickets/CorregirCierreDialog";

interface Ticket {
  id: number;
  ticket_number: number;
  solicitante?: string;
  prioridad: string;
  category_l1: string | null;
  creation_time: string;
  closing_time: string | null;
  propietario: string | null;
}

export default function ServerDataTable({ rows }: { rows: Ticket[] }) {
  const [ticketEnEdicion, setTicketEnEdicion] = useState<Ticket | null>(null);

  const columns: GridColDef[] = [
    { field: "ticket_number", headerName: "Ticket", width: 100 },
    { field: "propietario", headerName: "Propietario", width: 160 },
    { field: "solicitante", headerName: "Solicitante", width: 200 },
    { field: "prioridad", headerName: "Prioridad", width: 110 },
    { field: "category_l1", headerName: "Categoría", width: 260 },
    { field: "creation_time", headerName: "Creado", width: 170 },
    {
      field: "closing_time",
      headerName: "Hora de cierre",
      width: 190,
      renderCell: (params) => {
        if (params.value) return params.value;
        return (
          <Tooltip title="Sin hora de cierre — clic para corregir">
            <IconButton
              size="small"
              color="warning"
              onClick={() => setTicketEnEdicion(params.row as Ticket)}
            >
              <WarningAmberIcon fontSize="small" />
            </IconButton>
          </Tooltip>
        );
      },
    },
  ];

  return (
    <div style={{ height: 500, width: "100%" }}>
      <DataGrid
        rows={rows}
        columns={columns}
        pageSizeOptions={[25, 50, 100]}
        initialState={{ pagination: { paginationModel: { pageSize: 25 } } }}
      />

      {ticketEnEdicion && (
        <CorregirCierreDialog
          ticketId={ticketEnEdicion.id}
          ticketNumber={ticketEnEdicion.ticket_number}
          open={!!ticketEnEdicion}
          onClose={() => setTicketEnEdicion(null)}
        />
      )}
    </div>
  );
}
