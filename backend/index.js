import express from "express";
import dotenv from "dotenv";
import cors from "cors";
import morgan from "morgan";
import { connectToDB } from "./src/config/db.js";
import authRoutes from "./src/routes/auth.js";
import productRoutes from "./src/routes/product.js";
import trackingRoutes from "./src/routes/tracking.js";
import alertRoutes from "./src/routes/alert.js";
import notificationRoutes from "./src/routes/notification.js";

dotenv.config();

const app = express();

const PORT = process.env.PORT || 3000;

// Middleware
app.use(express.json());
app.use(cors());
app.use(morgan("dev"));

// Routes
app.use("/api/auth",authRoutes);
app.use("/api/products", productRoutes);
app.use("/api/tracking",trackingRoutes);
app.use("/api/alerts",alertRoutes);
app.use("/api/notifications",notificationRoutes);

// Test route
app.get("/", (req, res) => {
    res.json({
        success: true,
        message: "Price Tracker API is running",
    });
});

// Database
connectToDB();

// Server
app.listen(PORT, () => {
    console.log(`Server running on port ${PORT}`);
});