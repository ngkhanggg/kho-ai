type HeadingTitle = {
    title: string
}
export default function PageHeading({ title }: HeadingTitle) {
    return (
        <>
        <h1 className="text-scrim-shadow text-3xl font-semibold">{title}</h1>
        </>
    )
}