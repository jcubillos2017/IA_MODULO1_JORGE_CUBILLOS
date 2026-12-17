import { useRouteError, useNavigate } from "react-router-dom";
import { Box, Typography, Button } from "@mui/material";

export default function ErrorBoundary() {
  const error = useRouteError();
  const navigate = useNavigate();
  console.error(error);

  return (
    <Box display="flex" flexDirection="column" alignItems="center" justifyContent="center" minHeight="100vh" gap={2}>
      <Typography variant="h5">Ocurrió un error inesperado</Typography>
      <Button variant="contained" onClick={() => navigate("/")}>Volver al inicio</Button>
    </Box>
  );
}
