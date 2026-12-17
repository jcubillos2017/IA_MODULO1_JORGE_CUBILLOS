import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { IconButton, Table, TableBody, TableCell, TableHead, TableRow } from "@mui/material";
import { ArrowUpward, ArrowDownward } from "@mui/icons-material";
import axiosInstance from "@/api/axiosInstance";

interface Regla {
  id: number;
  keyword: string;
  category_l1: string;
  prioridad_regla: number;
}

export default function CategoryRulesView() {
  const queryClient = useQueryClient();

  const { data: reglas = [] } = useQuery<Regla[]>({
    queryKey: ["category-keywords"],
    queryFn: () => axiosInstance.get("/category-keywords").then((r) => r.data),
  });

  const reordenar = useMutation({
    mutationFn: (orden: { id: number; prioridad_regla: number }[]) =>
      axiosInstance.put("/category-keywords/reordenar", { orden }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["category-keywords"] }),
  });

  const moverRegla = (index: number, direccion: -1 | 1) => {
    const nuevoOrden = [...reglas];
    const targetIndex = index + direccion;
    if (targetIndex < 0 || targetIndex >= nuevoOrden.length) return;

    [nuevoOrden[index], nuevoOrden[targetIndex]] = [nuevoOrden[targetIndex], nuevoOrden[index]];

    const payload = nuevoOrden.map((r, i) => ({ id: r.id, prioridad_regla: (i + 1) * 10 }));
    reordenar.mutate(payload);
  };

  return (
    <Table>
      <TableHead>
        <TableRow>
          <TableCell>Orden</TableCell>
          <TableCell>Palabra clave</TableCell>
          <TableCell>Categoría</TableCell>
          <TableCell>Acciones</TableCell>
        </TableRow>
      </TableHead>
      <TableBody>
        {reglas.map((regla, index) => (
          <TableRow key={regla.id}>
            <TableCell>{regla.prioridad_regla}</TableCell>
            <TableCell>{regla.keyword}</TableCell>
            <TableCell>{regla.category_l1}</TableCell>
            <TableCell>
              <IconButton size="small" onClick={() => moverRegla(index, -1)} disabled={index === 0}>
                <ArrowUpward fontSize="small" />
              </IconButton>
              <IconButton size="small" onClick={() => moverRegla(index, 1)} disabled={index === reglas.length - 1}>
                <ArrowDownward fontSize="small" />
              </IconButton>
            </TableCell>
          </TableRow>
        ))}
      </TableBody>
    </Table>
  );
}
