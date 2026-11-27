import { useEffect} from "react";

export function Loader(prop) {

    useEffect(() => {
        let ani_objects = [];
        const dots = document.querySelectorAll(".dot");
        dots.forEach((dot, index) => {
            let animation = dot.animate(
                [
                    { transform: "translateY(0px)" },
                    { transform: `translateY(-8px)` }
                ],
                {
                    duration: 500,
                    delay: (index + 1) * 100,
                    easing: "ease-in",
                    fill: "forwards",
                    direction: "alternate",
                    iterations: Infinity

                }
            )
            ani_objects = [...ani_objects,animation];
        })

        return ()=>{
            const l = ani_objects.length;
            for(let i=0;i<l;i++){
                ani_objects[i].cancel();
            }
        }

    }, [])

    return (
        <div className="loader-container">
            <span>{prop.pretext}</span>
            <div className="dots-wrapper">
                <span className="dot"></span>
                <span className="dot"></span>
                <span className="dot"></span>
            </div>
        </div>
    )
}