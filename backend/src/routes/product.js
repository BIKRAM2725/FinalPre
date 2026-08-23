import express from "express";

import {
    createProduct,
    getProducts,
    getSingleProduct,
    searchProducts,
    similarProducts,
    getPriceHistory,
} from "../controllers/product.js";

const router = express.Router();

router.post("/", createProduct);
router.get("/", getProducts);
router.get("/:id", getSingleProduct);
router.get("/search/:keyword", searchProducts);
router.get("/:id/similar", similarProducts);
router.get("/:id/history",getPriceHistory);

export default router;