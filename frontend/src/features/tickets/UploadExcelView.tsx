import { useState, useRef } from "react";
import { useMutation } from "@tanstack/react-query";
import {
  Box,
  Button,
  Paper,
  Typography,
  Alert,
  CircularProgress,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
} from "@mui/material";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import ErrorIcon from "@mui/icons-material/Error";
import DeleteIcon from "@mui/icons-material/Delete";
import IconButton from "@mui/material/IconButton";
import axiosInstance from "@/api/axiosInstance";

interface UploadResponse {
  mensaje: string;
  tickets_insertados: number;
}

interface HistorialItem {
  archivo: string;
  fecha: string;
  tickets_insertados: number;
  exito: boolean;
  detalle?: string;
}

export default function UploadExcelView() {
  const [archivoSeleccionado, setArchivoSeleccionado] = useState<File | null>(null);
  const [historial, setHistorial] = useState<HistorialItem[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);

  const upload = useMutation({
    mutationFn: async (file: File) => {
      const formData = new FormData();
      formData.append("file", file);
      const { data } = await axiosInstance.post<UploadResponse>(
        "/tickets/upload-excel",
        formData,
        { headers: { "Content-Type": "multipart/form-data" } }
      );
      return data;
    },
    onSuccess: (data, file) => {
      setHistorial((prev) => [
        {
          archivo: file.name,
          fecha: new Date().toLocaleString("es-CL"),
          tickets_insertados: data.tickets_insertados,
          exito: true,
        },
        ...prev,
      ]);
      setArchivoSeleccionado(null);
      if (inputRef.current) inputRef.current.value = "";
    },
    onError: (error: any, file) => {
      const detalle =
        error?.response?.data?.detail || "Error inesperado al procesar el archivo";
      setHistorial((prev) => [
        {
          archivo: file.name,
          fecha: new Date().toLocaleString("es-CL"),
          tickets_insertados: 0,
          exito: false,
          detalle,
        },
        ...prev,
      ]);
    },
  });

  const handleSeleccionarArchivo = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith(".xlsx")) {
      alert("Solo se aceptan archivos .xlsx");
      e.target.value = "";
      return;
    }
    if (file.size > 20 * 1024 * 1024) {
      alert("El archivo excede el tamaño máximo permitido (20MB)");
      e.target.value = "";
      return;
    }
    setArchivoSeleccionado(file);
  };

  const handleSubir = () => {
    if (archivoSeleccionado) {
      upload.mutate(archivoSeleccionado);
    }
  };

  const handleEliminarSeleccion = () => {
    setArchivoSeleccionado(null);
    if (inputRef.current) inputRef.current.value = "";
  };

  return (
    <Box maxWidth={600}>
      <Typography variant="h5" mb={1}>
        Carga manual de Excel
      </Typography>
      <Typography variant="body2" color="text.secondary" mb={3}>
        Usa esta opción como respaldo si la ingesta automática desde el correo
        de KACE no procesó el archivo del mes (falla de conexión, correo no
        llegó, etc.). El resultado es idéntico al de la ingesta automática.
      </Typography>

      <Paper variant="outlined" sx={{ p: 3, mb: 3 }}>
        <Box
          display="flex"
          flexDirection="column"
          alignItems="center"
          gap={2}
          py={3}
          sx={{
            border: "2px dashed",
            borderColor: "divider",
            borderRadius: 1,
          }}
        >
          <UploadFileIcon sx={{ fontSize: 48, color: "text.secondary" }} />

          <input
            ref={inputRef}
            type="file"
            accept=".xlsx"
            hidden
            id="excel-upload-input"
            onChange={handleSeleccionarArchivo}
          />
          <label htmlFor="excel-upload-input">
            <Button variant="outlined" component="span">
              Seleccionar archivo .xlsx
            </Button>
          </label>

          {archivoSeleccionado && (
            <Box display="flex" alignItems="center" gap={1}>
              <Typography variant="body2">{archivoSeleccionado.name}</Typography>
              <IconButton
                size="small"
                color="error"
                aria-label="Eliminar archivo seleccionado"
                onClick={handleEliminarSeleccion}
                disabled={upload.isPending}
              >
                <DeleteIcon fontSize="small" />
              </IconButton>
            </Box>
          )}

          <Button
            variant="contained"
            disabled={!archivoSeleccionado || upload.isPending}
            onClick={handleSubir}
            startIcon={upload.isPending ? <CircularProgress size={16} /> : undefined}
          >
            {upload.isPending ? "Procesando..." : "Subir y procesar"}
          </Button>
        </Box>
      </Paper>

      {historial.length > 0 && (
        <>
          <Typography variant="subtitle1" mb={1}>
            Historial de esta sesión
          </Typography>
          <List dense>
            {historial.map((item, idx) => (
              <ListItem key={idx}>
                <ListItemIcon>
                  {item.exito ? (
                    <CheckCircleIcon color="success" />
                  ) : (
                    <ErrorIcon color="error" />
                  )}
                </ListItemIcon>
                <ListItemText
                  primary={item.archivo}
                  secondary={
                    item.exito
                      ? `${item.tickets_insertados} tickets insertados — ${item.fecha}`
                      : `${item.detalle} — ${item.fecha}`
                  }
                />
              </ListItem>
            ))}
          </List>
        </>
      )}

      {upload.isError && !historial[0]?.exito && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {(upload.error as any)?.response?.data?.detail ||
            "No se pudo procesar el archivo. Revisa el formato de columnas."}
        </Alert>
      )}
    </Box>
  );
}
