import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  TextField,
  Alert,
} from "@mui/material";
import axiosInstance from "@/api/axiosInstance";

interface Props {
  ticketId: number;
  ticketNumber: number;
  open: boolean;
  onClose: () => void;
}

export default function CorregirCierreDialog({ ticketId, ticketNumber, open, onClose }: Props) {
  const [closingTime, setClosingTime] = useState("");
  const queryClient = useQueryClient();

  const corregir = useMutation({
    mutationFn: () =>
      axiosInstance.patch(`/tickets/${ticketId}/cierre`, {
        closing_time: new Date(closingTime).toISOString(),
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tickets"] });
      queryClient.invalidateQueries({ queryKey: ["informe-mensual"] });
      onClose();
    },
  });

  return (
    <Dialog open={open} onClose={onClose} maxWidth="xs" fullWidth>
      <DialogTitle>Corregir hora de cierre — Ticket #{ticketNumber}</DialogTitle>
      <DialogContent>
        <TextField
          fullWidth
          type="datetime-local"
          label="Hora de cierre"
          margin="normal"
          InputLabelProps={{ shrink: true }}
          value={closingTime}
          onChange={(e) => setClosingTime(e.target.value)}
        />
        {corregir.isError && (
          <Alert severity="error" sx={{ mt: 1 }}>
            {(corregir.error as any)?.response?.data?.detail || "No se pudo actualizar"}
          </Alert>
        )}
      </DialogContent>
      <DialogActions>
        <Button onClick={onClose}>Cancelar</Button>
        <Button
          variant="contained"
          disabled={!closingTime || corregir.isPending}
          onClick={() => corregir.mutate()}
        >
          Guardar
        </Button>
      </DialogActions>
    </Dialog>
  );
}
