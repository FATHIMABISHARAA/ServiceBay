
import { describe, expect, it } from 'vitest'
import { getDuplicatePackageServices } from './servicePackageUtils'

describe('getDuplicatePackageServices', () => {
  it('returns no duplicates when the worksheet is empty', () => {
    const result = getDuplicatePackageServices(
      [],
      [{ id: 1, service_package: 10, service_item: 100 }],
      10
    )

    expect(result).toEqual([])
  })

  it('identifies an existing service in the selected package', () => {
    const workItems = [
      { service_item: 100 },
    ]

    const packageItems = [
      { id: 1, service_package: 10, service_item: 100 },
      { id: 2, service_package: 10, service_item: 200 },
    ]

    const result = getDuplicatePackageServices(
      workItems,
      packageItems,
      10
    )

    expect(result).toEqual([
      { id: 1, service_package: 10, service_item: 100 },
    ])
  })

  it('identifies multiple duplicate services', () => {
    const workItems = [
      { service_item: 100 },
      { service_item: 200 },
    ]

    const packageItems = [
      { id: 1, service_package: 10, service_item: 100 },
      { id: 2, service_package: 10, service_item: 200 },
      { id: 3, service_package: 10, service_item: 300 },
    ]

    const result = getDuplicatePackageServices(
      workItems,
      packageItems,
      10
    )

    expect(result).toHaveLength(2)
  })

  it('ignores items belonging to another package', () => {
    const workItems = [
      { service_item: 100 },
    ]

    const packageItems = [
      { id: 1, service_package: 20, service_item: 100 },
    ]

    const result = getDuplicatePackageServices(
      workItems,
      packageItems,
      10
    )

    expect(result).toEqual([])
  })

  it('returns no duplicates when package items are empty', () => {
    const result = getDuplicatePackageServices(
      [{ service_item: 100 }],
      [],
      10
    )

    expect(result).toEqual([])
  })

  it('detects duplicates when service IDs have different data types', () => {
    const workItems = [
      { service_item: 100 },
    ]

    const packageItems = [
      { id: 1, service_package: '10', service_item: '100' },
      { id: 2, service_package: '10', service_item: '200' },
    ]

    const result = getDuplicatePackageServices(
      workItems,
      packageItems,
      10
    )

    expect(result).toEqual([
      { id: 1, service_package: '10', service_item: '100' },
    ])
  })



})
