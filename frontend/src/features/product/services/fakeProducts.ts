import { Product } from "../types/types";

const monkeImgURL1 =
  "data:image/jpeg;base64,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";

const monkeImgURL2 =
  "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSwxOMH2rLwVoxoU1vnk0GWyRiaSqBt7niMquU55tE1Mw&s=10";
const monkeImgURL3 =
  "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS-b00PnKNYtXmnriojc7mJyq6_j6w3Awk9ypf0Y6A30A&s=10";
const monkeImgURL4 =
  "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRz19syZ3lgUCrIAyvdSOxMMy8KJ60Jav875Lc1oMI7xg&s=10";
const monkeImgURL5 =
  "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSl8cobFIGjRcgH3taVSTc_Ri_OQxrrENQRVzU3UHYRQg&s=10";
export const fakeProducts: Product[] = [
  {
    name: "Product Monkey",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7123,
    status: "active",
    img: monkeImgURL2,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "active",
    img: monkeImgURL3,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "active",
    img: monkeImgURL5,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "deactive",
    img: monkeImgURL4,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "active",
    img: monkeImgURL1,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "deactive",
    img: monkeImgURL3,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "active",
    img: monkeImgURL3,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "deactive",
    img: monkeImgURL4,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "deactive",
    img: monkeImgURL1,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "active",
    img: monkeImgURL5,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "deactive",
    img: monkeImgURL2,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "deactive",
    img: monkeImgURL2,
  },
  {
    name: "Product Name",
    sku: "0123456789",
    cat: "sigma",
    price: 6.7,
    status: "deactive",
    img: monkeImgURL1,
  },
];
