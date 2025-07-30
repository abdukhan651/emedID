"use client"

import * as React from "react"
import { ChevronRight, Home } from "lucide-react"
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import Link from "next/link"

export interface BreadcrumbItem {
  label: string
  href?: string
  icon?: React.ComponentType<{ className?: string }>
}

export interface BreadcrumbProps {
  items: BreadcrumbItem[]
  className?: string
  separator?: React.ReactNode
}

const Breadcrumb = React.forwardRef<HTMLElement, BreadcrumbProps>(
  ({ items, className, separator = <ChevronRight className="h-4 w-4" />, ...props }, ref) => {
    return (
      <nav
        ref={ref}
        aria-label="Breadcrumb"
        className={cn("flex items-center space-x-1 text-sm text-muted-foreground", className)}
        {...props}
      >
        <ol className="flex items-center space-x-1">
          {items.map((item, index) => {
            const isLast = index === items.length - 1
            const Icon = item.icon

            return (
              <li key={index} className="flex items-center">
                {index > 0 && (
                  <span className="mx-2 text-muted-foreground/50">
                    {separator}
                  </span>
                )}
                {item.href && !isLast ? (
                  <Link href={item.href}>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="h-auto p-1 text-sm font-normal hover:text-foreground"
                    >
                      {Icon && <Icon className="mr-1 h-3 w-3" />}
                      {item.label}
                    </Button>
                  </Link>
                ) : (
                  <span
                    className={cn(
                      "flex items-center text-sm",
                      isLast ? "text-foreground font-medium" : "text-muted-foreground"
                    )}
                  >
                    {Icon && <Icon className="mr-1 h-3 w-3" />}
                    {item.label}
                  </span>
                )}
              </li>
            )
          })}
        </ol>
      </nav>
    )
  }
)

Breadcrumb.displayName = "Breadcrumb"

export { Breadcrumb }
