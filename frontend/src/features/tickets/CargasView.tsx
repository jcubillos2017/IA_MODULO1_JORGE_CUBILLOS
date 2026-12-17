import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Box,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  IconButton,
  Tooltip,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogContentText,
  DialogActions,
  Button,
  Alert,
  Chip,
} from "@mui/material";
import DeleteIcon from "@mui/icons-material/Delete";
import axiosInstance from "@/api/axiosInstance";

interface Carga {
  source_email_id: string;
  total_tickets: number;
  fecha_min: string;
  fecha_max: string;
}

function origenLegible(source: string): { label: string; tipo: "manual" | "correo" | "otro" } {
  if (source.startsWith("manual:")) {
    const partes = source.split(":");
    return { label: `Carga manual — ${partes[2] || "archivo desconocido"}`, tipo: "manual" };
  }
  if (source.startsWith("exchange:")) {
    return { label: `Correo automático (KACE)`, tipo: "correo" };
  }
  return { label: source, tipo: "otro" };
}

export default function CargasView() {
  const [cargaAEliminar, setCargaAEliminar] = useState<Carga | null>(null);
  const queryClient = useQueryClient();

  const { data: cargas = [], isLoading } = useQuery<Carga[]>({
    queryKey: ["cargas"],
    queryFn: () => axiosInstance.get("/tickets/cargas").then((r) => r.data),
  });

  const eliminar = useMutation({
    mutationFn: (sourceEmailId: string) =>
      axiosInstance.post("/tickets/cargas/eliminar", { source_email_id: sourceEmailId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cargas"] });
      queryClient.invalidateQueries({ queryKey: ["tickets"] });
      queryClient.invalidateQueries({ queryKey: ["informe-mensual"] });
      setCargaAEliminar(null);
    },
  });

  return (
    <Box>
      <Typography variant="h5" mb={1}>
        Cargas realizadas
      </Typography>
      <Typography variant="body2" color="text.secondary" mb={3}>
        Cada fila agrupa los tickets según su origen (un archivo subido
        manualmente o un correo procesado automáticamente). Eliminar una
        carga borra permanentemente todos sus tickets — no se puede deshacer.
      </Typography>

      {!isLoading && cargas.length === 0 && (
        <Alert severity="info">No hay cargas registradas todavía.</Alert>
      )}

      {cargas.length > 0 && (
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Origen</TableCell>
              <TableCell>Tickets</TableCell>
              <TableCell>Rango de fechas</TableCell>
              <TableCell>Acciones</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {cargas.map((carga) => {
              const { label, tipo } = origenLegible(carga.source_email_id);
              return (
                <TableRow key={carga.source_email_id}>
                  <TableCell>
                    <Chip
                      size="small"
                      label={tipo === "manual" ? "Manual" : tipo === "correo" ? "Correo" : "Otro"}
                      color={tipo === "manual" ? "primary" : tipo === "correo" ? "success" : "default"}
                      sx={{ mr: 1 }}
                    />
                    {label}
                  </TableCell>
                  <TableCell>{carga.total_tickets}</TableCell>
                  <TableCell>
                    {new Date(carga.fecha_min).toLocaleDateString("es-CL")} —{" "}
                    {new Date(carga.fecha_max).toLocaleDateString("es-CL")}
                  </TableCell>
                  <TableCell>
                    <Tooltip title="Eliminar esta carga completa">
                      <IconButton
                        size="small"
                        color="error"
                        onClick={() => setCargaAEliminar(carga)}
                      >
                        <DeleteIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      )}

      <Dialog open={!!cargaAEliminar} onClose={() => setCargaAEliminar(null)}>
        <DialogTitle>¿Eliminar esta carga?</DialogTitle>
        <DialogContent>
          <DialogContentText>
            Vas a eliminar <strong>{cargaAEliminar?.total_tickets}</strong> tickets
            del origen "{cargaAEliminar && origenLegible(cargaAEliminar.source_email_id).label}".
            Esta acción es <strong>permanente e irreversible</strong> — no hay
            forma de deshacerla desde la aplicación.
          </DialogContentText>
          {eliminar.isError && (
            <Alert severity="error" sx={{ mt: 2 }}>
              {(eliminar.error as any)?.response?.data?.detail || "No se pudo eliminar la carga"}
            </Alert>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setCargaAEliminar(null)}>Cancelar</Button>
          <Button
            color="error"
            variant="contained"
            disabled={eliminar.isPending}
            onClick={() => cargaAEliminar && eliminar.mutate(cargaAEliminar.source_email_id)}
          >
            {eliminar.isPending ? "Eliminando..." : "Sí, eliminar permanentemente"}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
